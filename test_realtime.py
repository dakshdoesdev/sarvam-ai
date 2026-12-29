import asyncio
import json
import queue
import threading
import time
import unittest
from http.client import HTTPConnection
from threading import Thread
from unittest.mock import patch

import realtime
import server
import test_memory
import voice


def make_fake_runner(emit_partial=True, fail_on_start=False, hold_open=False):
    received_chunks = []
    cancelled_flag = {'cancelled': False, 'ended': False}

    async def runner(stream, api_key):
        if fail_on_start:
            stream._fail(realtime.map_error('invalid_subscription_key'))
            return
        stream._mark_ready()
        if emit_partial:
            stream._push_transcript('partial', 0, 'ten minutes prob')
        while not stream._is_cancelled():
            if hold_open and stream._is_stopping():
                break
            try:
                item = stream._pop_frame(0.05)
            except queue.Empty:
                if stream._is_stopping():
                    break
                continue
            if item is None:
                break
            received_chunks.append(item)
            if emit_partial and len(received_chunks) == 1:
                stream._push_transcript('partial', 0, 'ten minutes probability')
        if stream._is_cancelled():
            cancelled_flag['cancelled'] = True
            return
        cancelled_flag['ended'] = True
        if emit_partial:
            stream._push_transcript('final', 0, 'ten minutes probability one question')
        stream._mark_done(audio_duration_s=round(stream.total_bytes / 32000, 2))

    return runner, received_chunks, cancelled_flag


class RealtimeTests(unittest.TestCase):
    setUp = test_memory.Tests.setUp
    call = test_memory.Tests.call

    def test_upstream_url_and_sanitization(self):
        url = realtime.upstream_url('en-IN')
        self.assertTrue(url.startswith('wss://api.sarvam.ai/speech-to-text-realtime/ws?'))
        self.assertIn('model=saaras%3Av4', url)
        self.assertIn('language_code=en-IN', url)
        self.assertIn('encoding=linear16', url)
        self.assertIn('sample_rate=16000', url)
        self.assertIn('endpointing=vad', url)
        with self.assertRaises(ValueError):
            realtime.upstream_url('xx-XX')
        self.assertEqual(realtime.clean_transcript('  hello\x00\x07  world\n'), 'hello world')

    def test_partial_then_final_and_no_persistence(self):
        runner, chunks, flags = make_fake_runner()
        relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        info = relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
        sid = info['stream_id']
        self.assertEqual(info['model'], 'saaras:v4')
        self.assertEqual(info['sample_rate'], 16000)

        # Partial event arrives BEFORE stop.
        p1 = relay.poll(self.a, {'stream_id': sid, 'since': 0})
        self.assertTrue(any(e['type'] == 'partial' for e in p1['events']))
        self.assertFalse(p1['done'])

        # Append sequential 3200-byte PCM chunks.
        r0 = relay.append(self.a, sid, 0, b'\x01\x00' * 1600, 'adult-send')
        r1 = relay.append(self.a, sid, 1, b'\x02\x00' * 1600, 'adult-send')
        self.assertTrue(r0['accepted'] and r1['accepted'])
        self.assertEqual(r1['next_seq'], 2)

        # Wait briefly for second partial while still active.
        p2 = relay.poll(self.a, {'stream_id': sid, 'since': p1['cursor']})
        self.assertTrue(any(e['type'] == 'partial' and 'probability' in e['text'] for e in p2['events']))

        # Stop and collect flushed final event.
        relay.stop(self.a, {'stream_id': sid, 'cancel': False})
        cursor = p2['cursor']
        final_events = []
        done = False
        for _ in range(30):
            res = relay.poll(self.a, {'stream_id': sid, 'since': cursor})
            cursor = res['cursor']
            final_events.extend(res['events'])
            if res['done']:
                done = True
                self.assertEqual(res['audio_duration_s'], 0.2)
                break
        self.assertTrue(done)
        self.assertTrue(flags['ended'])
        self.assertEqual(len(chunks), 2)
        self.assertTrue(any(e['type'] == 'final' and 'one question' in e['text'] for e in final_events))

        # No transcript persisted to SQLite.
        raw_db = self.file.read_bytes()
        self.assertNotIn(b'probability', raw_db)
        self.assertNotIn(b'one question', raw_db)
        self.assertEqual(self.call()['attempts'], [])
        self.assertIsNone(self.call()['plan']['value'])
        relay.shutdown()

    def test_start_validation_and_limits(self):
        runner, _, _ = make_fake_runner(hold_open=True)
        relay = realtime.RelayManager(runner=runner, max_global=2, key_provider=lambda: 'fake-key')
        # Invalid consent/role/live/language/session do not consume budget.
        bad_cases = [
            (self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, False, 'adult-send'),
            (self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'missing'),
            (self.a, {'role': 'student', 'consent': True, 'language': 'en-IN'}, True, 'adult-send'),
            (self.a, {'role': 'adult', 'consent': False, 'language': 'en-IN'}, True, 'adult-send'),
            (self.a, {'role': 'adult', 'consent': True, 'language': 'fr-FR'}, True, 'adult-send'),
            ('nonexistent', {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send'),
        ]
        for s, payload, live, consent in bad_cases:
            with self.assertRaises(ValueError):
                relay.start(self.db, s, payload, live, consent)
        with self.db.connect() as db:
            self.assertEqual(db.execute('select count(*) from speech_budget').fetchone()[0], 0)

        # Missing API key fails closed with RuntimeError.
        no_key_relay = realtime.RelayManager(runner=runner, key_provider=lambda: None)
        with self.assertRaises(RuntimeError):
            no_key_relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')

        # Per-session cap = 1.
        s1 = relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
        with self.assertRaises(OverflowError):
            relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')

        # Cross-session access rejected.
        with self.assertRaises(KeyError):
            relay.poll(self.b, {'stream_id': s1['stream_id'], 'since': 0})
        with self.assertRaises(KeyError):
            relay.append(self.b, s1['stream_id'], 0, b'\x00\x00', 'adult-send')
        with self.assertRaises(KeyError):
            relay.stop(self.b, {'stream_id': s1['stream_id'], 'cancel': True})

        # Global cap = 2.
        s2 = relay.start(self.db, self.b, {'role': 'adult', 'consent': True, 'language': 'hi-IN'}, True, 'adult-send')
        c = self.db.session()
        with self.assertRaises(OverflowError):
            relay.start(self.db, c, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')

        # Cancel wipes events immediately and frees slot.
        relay.stop(self.a, {'stream_id': s1['stream_id'], 'cancel': True})
        with self.assertRaises(KeyError):
            relay.poll(self.a, {'stream_id': s1['stream_id'], 'since': 0})
        relay.drop_session(self.b)
        with self.assertRaises(KeyError):
            relay.poll(self.b, {'stream_id': s2['stream_id'], 'since': 0})
        relay.shutdown()

    def test_chunk_sequence_and_queue_overflow(self):
        # Runner that never pops outbound queue so we can verify bounded queue cap.
        async def stalled_runner(stream, api_key):
            stream._mark_ready()
            while not stream._is_cancelled() and not stream._is_stopping():
                await asyncio.sleep(0.05)
            stream._mark_done()

        relay = realtime.RelayManager(runner=stalled_runner, key_provider=lambda: 'fake-key')
        info = relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
        sid = info['stream_id']

        # Missing consent header on append rejected.
        with self.assertRaises(PermissionError):
            relay.append(self.a, sid, 0, b'\x00\x00', None)
        # Odd-length, empty, oversize rejected.
        for bad in (b'', b'\x00', b'\x00' * (realtime.MAX_CHUNK_BYTES + 2)):
            with self.assertRaises(ValueError):
                relay.append(self.a, sid, 0, bad, 'adult-send')
        # Wrong seq rejected.
        with self.assertRaises(ValueError):
            relay.append(self.a, sid, 1, b'\x00\x00', 'adult-send')
        # Fill bounded queue exactly.
        for i in range(realtime.MAX_QUEUE_FRAMES):
            relay.append(self.a, sid, i, b'\x00' * 3200, 'adult-send')
        with self.assertRaises(OverflowError):
            relay.append(self.a, sid, realtime.MAX_QUEUE_FRAMES, b'\x00' * 3200, 'adult-send')
        relay.shutdown()

    def test_rate_budget_enforced(self):
        runner, _, _ = make_fake_runner(emit_partial=False)
        relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        with patch('realtime.time.time', return_value=1000):
            for _ in range(4):
                s = relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
                relay.stop(self.a, {'stream_id': s['stream_id'], 'cancel': True})
            with self.assertRaises(OverflowError):
                relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
        relay.shutdown()

    def test_http_and_https_boundaries(self):
        runner, _, _ = make_fake_runner()
        # Live HTTPS owner proxy.
        app = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        app.tls_proxy = True
        app.owner = 'owner@example.invalid'
        app.public_host = 'recall.example.invalid'
        app.store = self.db
        app.relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        Thread(target=app.serve_forever, daemon=True).start()
        self.addCleanup(app.relay.shutdown)
        self.addCleanup(app.server_close)
        self.addCleanup(app.shutdown)

        conn = HTTPConnection(*app.server_address)
        self.addCleanup(conn.close)
        base = {'Host': app.public_host, 'Tailscale-User-Login': app.owner}
        conn.request('GET', '/', headers=base)
        r = conn.getresponse()
        self.assertEqual(r.status, 200)
        cookie = r.getheader('Set-Cookie').split(';')[0]
        r.read()

        hdr = {**base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
               'Content-Type': 'application/json', 'X-Voice-Consent': 'adult-send'}
        body = json.dumps({'role': 'adult', 'consent': True, 'language': 'en-IN'})

        # Missing consent header -> 403.
        no_consent = {k: v for k, v in hdr.items() if k != 'X-Voice-Consent'}
        conn.request('POST', '/live/start', body, headers=no_consent)
        resp = conn.getresponse()
        self.assertEqual(resp.status, 403)
        resp.read()

        # Wrong origin / spoofed owner / bad host -> 403.
        for bad in ({'Origin': 'http://' + app.public_host}, {'Tailscale-User-Login': 'other@example.invalid'}, {'Host': 'evil'}):
            conn.request('POST', '/live/start', body, headers={**hdr, **bad})
            resp = conn.getresponse()
            self.assertEqual(resp.status, 403)
            resp.read()

        # Valid start -> append -> poll -> stop.
        conn.request('POST', '/live/start', body, headers=hdr)
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        sid = json.loads(resp.read())['stream_id']

        pcm = b'\x01\x00' * 1600
        conn.request('POST', '/live/append', pcm, headers={
            **base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/octet-stream', 'X-Voice-Consent': 'adult-send',
            'X-Stream-Id': sid, 'X-Seq': '0',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        resp.read()

        # Missing consent on append -> 403.
        conn.request('POST', '/live/append', pcm, headers={
            **base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/octet-stream', 'X-Stream-Id': sid, 'X-Seq': '1',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 403)
        resp.read()

        # Poll returns partial.
        conn.request('POST', '/live/poll', json.dumps({'stream_id': sid, 'since': 0}), headers={
            **base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/json',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        polled = json.loads(resp.read())
        self.assertTrue(any(e['type'] == 'partial' for e in polled['events']))

        # Cancel stop -> 200, subsequent poll -> 404.
        conn.request('POST', '/live/stop', json.dumps({'stream_id': sid, 'cancel': True}), headers={
            **base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/json',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        resp.read()
        conn.request('POST', '/live/poll', json.dumps({'stream_id': sid, 'since': 0}), headers={
            **base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/json',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 404)
        resp.read()

        # HTTP phone proxy must ALWAYS reject /live/start.
        mock_app = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        mock_app.tls_proxy = False
        mock_app.owner = 'owner@example.invalid'
        mock_app.public_host = 'recall.example.invalid:8766'
        mock_app.store = self.db
        mock_app.relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        Thread(target=mock_app.serve_forever, daemon=True).start()
        self.addCleanup(mock_app.relay.shutdown)
        self.addCleanup(mock_app.server_close)
        self.addCleanup(mock_app.shutdown)
        mconn = HTTPConnection(*mock_app.server_address)
        self.addCleanup(mconn.close)
        mconn.request('POST', '/live/start', body, headers={
            'Host': mock_app.public_host, 'Tailscale-User-Login': mock_app.owner,
            'Origin': 'http://' + mock_app.public_host, 'X-Recall': 'v2',
            'Content-Type': 'application/json', 'X-Voice-Consent': 'adult-send',
        })
        resp = mconn.getresponse()
        self.assertEqual(resp.status, 400)
        resp.read()

    def test_upstream_error_no_key_leak_and_no_retry(self):
        calls = {'n': 0}

        async def bad_runner(stream, api_key):
            calls['n'] += 1
            stream._fail(realtime.map_error('invalid_subscription_key', f'bad key {api_key}'))

        relay = realtime.RelayManager(runner=bad_runner, key_provider=lambda: 'SECRET-TOKEN-123')
        with self.assertRaises(RuntimeError) as ctx:
            relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')
        self.assertNotIn('SECRET-TOKEN-123', str(ctx.exception))
        self.assertEqual(calls['n'], 1)
        relay.shutdown()

    def test_call_pip_adult_and_student_guardian_consent(self):
        runner, chunks, flags = make_fake_runner()
        relay = realtime.RelayManager(runner=runner, max_global=2, key_provider=lambda: 'fake-key')

        # Student without guardian_present / wrong consent / extra keys / adult-plan must fail without consuming budget.
        bad_payloads = [
            ({'intent': 'call_pip', 'role': 'student', 'consent': True, 'language': 'en-IN'}, 'guardian-send'),
            ({'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': False, 'language': 'en-IN'}, 'guardian-send'),
            ({'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': 1, 'language': 'en-IN'}, 'guardian-send'),
            ({'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': True, 'language': 'en-IN'}, 'adult-send'),
            ({'intent': 'call_pip', 'role': 'adult', 'consent': True, 'language': 'en-IN'}, 'guardian-send'),
            ({'intent': 'call_pip', 'role': 'adult', 'consent': True, 'guardian_present': True, 'language': 'en-IN'}, 'adult-send'),
            ({'intent': 'other', 'role': 'adult', 'consent': True, 'language': 'en-IN'}, 'adult-send'),
            ({'intent': 'call_pip', 'role': 'child', 'consent': True, 'guardian_present': True, 'language': 'en-IN'}, 'guardian-send'),
        ]
        for payload, consent in bad_payloads:
            with self.assertRaises(ValueError):
                relay.start(self.db, self.a, payload, True, consent)
        with self.db.connect() as db:
            self.assertEqual(db.execute('select count(*) from speech_budget').fetchone()[0], 0)

        # Valid Call Pip student stream with explicit guardian consent.
        info = relay.start(
            self.db,
            self.a,
            {'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': True, 'language': 'en-IN'},
            True,
            'guardian-send',
        )
        sid = info['stream_id']
        self.assertEqual(info['intent'], 'call_pip')
        self.assertEqual(info['role'], 'student')

        # Cross-consent append (adult-send on guardian-send stream) must be rejected.
        with self.assertRaises(PermissionError):
            relay.append(self.a, sid, 0, b'\x01\x00' * 1600, 'adult-send')

        # Matching guardian-send append succeeds.
        r0 = relay.append(self.a, sid, 0, b'\x01\x00' * 1600, 'guardian-send')
        self.assertTrue(r0['accepted'])

        # One stream per session shared across Adult Plan and Call Pip.
        with self.assertRaises(OverflowError):
            relay.start(self.db, self.a, {'role': 'adult', 'consent': True, 'language': 'en-IN'}, True, 'adult-send')

        # Poll returns partial with call_pip metadata before stop.
        p1 = relay.poll(self.a, {'stream_id': sid, 'since': 0})
        self.assertEqual(p1['intent'], 'call_pip')
        self.assertEqual(p1['role'], 'student')
        self.assertTrue(any(e['type'] == 'partial' for e in p1['events']))

        # Stop flushes final, does NOT persist or mutate attempts/plan.
        relay.stop(self.a, {'stream_id': sid, 'cancel': False})
        done = False
        cursor = p1['cursor']
        finals = []
        for _ in range(30):
            res = relay.poll(self.a, {'stream_id': sid, 'since': cursor})
            cursor = res['cursor']
            finals.extend(res['events'])
            if res['done']:
                done = True
                break
        self.assertTrue(done)
        self.assertTrue(any(e['type'] == 'final' for e in finals))
        self.assertEqual(len(chunks), 1)
        self.assertNotIn(b'probability', self.file.read_bytes())
        self.assertEqual(self.call()['attempts'], [])
        self.assertIsNone(self.call()['plan']['value'])

        # Valid Call Pip adult stream on separate session.
        a_info = relay.start(
            self.db,
            self.b,
            {'intent': 'call_pip', 'role': 'adult', 'consent': True, 'language': 'hi-IN'},
            True,
            'adult-send',
        )
        self.assertEqual(a_info['intent'], 'call_pip')
        self.assertEqual(a_info['role'], 'adult')
        with self.assertRaises(PermissionError):
            relay.append(self.b, a_info['stream_id'], 0, b'\x01\x00' * 1600, 'guardian-send')
        relay.stop(self.b, {'stream_id': a_info['stream_id'], 'cancel': True})
        relay.shutdown()

    def test_call_pip_https_and_listen_guardian_headers(self):
        import struct
        runner, _, _ = make_fake_runner()
        app = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        app.tls_proxy = True
        app.owner = 'owner@example.invalid'
        app.public_host = 'recall.example.invalid'
        app.store = self.db
        app.relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        Thread(target=app.serve_forever, daemon=True).start()
        self.addCleanup(app.relay.shutdown)
        self.addCleanup(app.server_close)
        self.addCleanup(app.shutdown)

        conn = HTTPConnection(*app.server_address)
        self.addCleanup(conn.close)
        base = {'Host': app.public_host, 'Tailscale-User-Login': app.owner}
        conn.request('GET', '/', headers=base)
        r = conn.getresponse()
        cookie = r.getheader('Set-Cookie').split(';')[0]
        r.read()

        common = {**base, 'Cookie': cookie, 'Origin': 'https://' + app.public_host, 'X-Recall': 'v2'}
        # Duplicate X-Voice-Consent header must be rejected with 403.
        body = json.dumps({'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': True, 'language': 'en-IN'}).encode()
        conn.putrequest('POST', '/live/start')
        for k, v in {**common, 'Content-Type': 'application/json'}.items():
            conn.putheader(k, v)
        conn.putheader('X-Voice-Consent', 'guardian-send')
        conn.putheader('X-Voice-Consent', 'adult-send')
        conn.putheader('Content-Length', str(len(body)))
        conn.endheaders(body)
        resp = conn.getresponse()
        self.assertEqual(resp.status, 403)
        resp.read()

        # Student start with mismatched adult-send header -> 400.
        conn.request('POST', '/live/start', body, headers={**common, 'Content-Type': 'application/json', 'X-Voice-Consent': 'adult-send'})
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        resp.read()

        # Student start with matching guardian-send header -> 200.
        conn.request('POST', '/live/start', body, headers={**common, 'Content-Type': 'application/json', 'X-Voice-Consent': 'guardian-send'})
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        sid = json.loads(resp.read())['stream_id']

        # Append with wrong consent header -> 403; matching -> 200.
        pcm = b'\x01\x00' * 1600
        conn.request('POST', '/live/append', pcm, headers={
            **common, 'Content-Type': 'application/octet-stream', 'X-Voice-Consent': 'adult-send',
            'X-Stream-Id': sid, 'X-Seq': '0',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 403)
        resp.read()
        conn.request('POST', '/live/append', pcm, headers={
            **common, 'Content-Type': 'application/octet-stream', 'X-Voice-Consent': 'guardian-send',
            'X-Stream-Id': sid, 'X-Seq': '0',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        resp.read()
        conn.request('POST', '/live/stop', json.dumps({'stream_id': sid, 'cancel': True}), headers={
            **common, 'Content-Type': 'application/json',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        resp.read()

        # Batch /listen guardian-send requires X-Guardian-Present: true.
        n = 32000
        wav_blob = struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', n + 36, b'WAVE', b'fmt ', 16, 1, 1, 16000, 32000, 2, 16, b'data', n) + bytes(n)
        conn.request('POST', '/listen', wav_blob, headers={
            **common, 'Content-Type': 'audio/wav', 'X-Voice-Consent': 'guardian-send', 'X-Language': 'en-IN',
        })
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        resp.read()
        with patch.dict('os.environ', SARVAM_API_KEY='fake-key'), patch('voice.provider', return_value={'transcript': 'probability clue'}):
            conn.request('POST', '/listen', wav_blob, headers={
                **common, 'Content-Type': 'audio/wav', 'X-Voice-Consent': 'guardian-send',
                'X-Guardian-Present': 'true', 'X-Language': 'en-IN',
            })
            resp = conn.getresponse()
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read())['transcript'], 'probability clue')

        # HTTP owner phone proxy rejects guardian-send /live/start and /listen.
        mock_app = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        mock_app.tls_proxy = False
        mock_app.owner = 'owner@example.invalid'
        mock_app.public_host = 'recall.example.invalid:8766'
        mock_app.store = self.db
        mock_app.relay = realtime.RelayManager(runner=runner, key_provider=lambda: 'fake-key')
        Thread(target=mock_app.serve_forever, daemon=True).start()
        self.addCleanup(mock_app.relay.shutdown)
        self.addCleanup(mock_app.server_close)
        self.addCleanup(mock_app.shutdown)
        mconn = HTTPConnection(*mock_app.server_address)
        self.addCleanup(mconn.close)
        mbase = {'Host': mock_app.public_host, 'Tailscale-User-Login': mock_app.owner,
                 'Origin': 'http://' + mock_app.public_host, 'X-Recall': 'v2'}
        mconn.request('POST', '/live/start', body, headers={**mbase, 'Content-Type': 'application/json', 'X-Voice-Consent': 'guardian-send'})
        resp = mconn.getresponse()
        self.assertEqual(resp.status, 400)
        resp.read()
        mconn.request('POST', '/listen', wav_blob, headers={**mbase, 'Content-Type': 'audio/wav', 'X-Voice-Consent': 'guardian-send', 'X-Guardian-Present': 'true', 'X-Language': 'en-IN'})
        resp = mconn.getresponse()
        self.assertEqual(resp.status, 400)
        resp.read()


if __name__ == '__main__':
    unittest.main()
