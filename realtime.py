"""Bounded, session-scoped server relay for Sarvam Realtime STT (saaras:v4).

Security properties:
- Server-side API-SUBSCRIPTION-KEY header only (never exposed to browser or subprotocol).
- In-memory only: no raw audio, API keys, or transcripts written to disk, logs, or SQLite.
- Strict per-session and global stream caps, max duration, idle timeout, and bounded queues.
- No automatic retries or reconnects on upstream failure.
"""
import asyncio
import base64
import json
import os
import queue
import secrets
import threading
import time
import unicodedata
import urllib.parse
import voice

WS_URL = 'wss://api.sarvam.ai/speech-to-text-realtime/ws'
MODEL = 'saaras:v4'
STREAM_TYPE = 'fast'
SAMPLE_RATE = 16000
ALLOWED_LANGUAGES = ('en-IN', 'hi-IN')
ALLOWED_CONSENT_HEADERS = ('adult-send', 'guardian-send')
ALLOWED_INTENTS = ('adult_plan', 'call_pip')

MAX_DURATION_S = 30.0
MAX_IDLE_S = 8.0
MAX_CHUNK_BYTES = 16000          # 500ms of 16kHz mono 16-bit PCM (client sends ~3200B / 100ms)
MAX_TOTAL_BYTES = 30 * 32000     # 30s max raw PCM
MAX_QUEUE_FRAMES = 25            # ~2.5s bounded outbound frame buffer
MAX_EVENTS = 160                 # bounded in-memory event list per stream
MAX_TEXT_LEN = 800
MAX_GLOBAL_STREAMS = 2
CONNECT_TIMEOUT_S = 6.0
FLUSH_TIMEOUT_S = 4.0
POLL_WAIT_S = 0.2
FINISHED_TTL_S = 30.0

SAFE_ERRORS = {
    'invalid_subscription_key': 'Speech service authentication failed.',
    'invalid_request': 'Speech stream configuration was rejected.',
    'invalid_model': 'Realtime speech model is unavailable.',
    'inactivity_timeout': 'Speech stream timed out waiting for audio.',
}


def has_websockets():
    try:
        import websockets  # noqa: F401
        return True
    except ImportError:
        return False


def available():
    return bool(os.getenv('SARVAM_API_KEY')) and has_websockets()


def clean_transcript(raw):
    if not isinstance(raw, str):
        return ''
    filtered = ''.join(c for c in raw if unicodedata.category(c)[0] in 'LMNPZ' or c.isspace())
    return ' '.join(filtered.split())[:MAX_TEXT_LEN]


def upstream_url(language, stream_type=STREAM_TYPE):
    if language not in ALLOWED_LANGUAGES:
        raise ValueError('Unsupported language')
    query = urllib.parse.urlencode({
        'language_code': language,
        'model': MODEL,
        'stream_type': stream_type,
        'mode': 'transcribe',
        'endpointing': 'vad',
        'encoding': 'linear16',
        'sample_rate': str(SAMPLE_RATE),
    })
    return f'{WS_URL}?{query}'


def map_error(code, message=''):
    if code in SAFE_ERRORS:
        return SAFE_ERRORS[code]
    text = (message or '').lower()
    if 'quota' in text or 'credit' in text or 'rate' in text:
        return 'Speech quota or rate limit reached. Type or try later.'
    return 'Live transcription interrupted. Type or try batch recording.'


def map_close_error(code):
    if code == 1003:
        return 'Speech quota, rate limit, or key rejected.'
    if code == 1008:
        return 'Speech stream timed out waiting for audio.'
    if code == 4000:
        return 'Realtime speech endpoint rejected this session.'
    return 'Live transcription disconnected. Type or try batch recording.'


async def _default_ws_runner(stream, api_key):
    """Run one Sarvam Realtime WSS session using pinned websockets client."""
    import websockets
    from websockets.exceptions import ConnectionClosed

    url = upstream_url(stream.language)
    headers = {'API-SUBSCRIPTION-KEY': api_key}

    async with websockets.connect(
        url,
        additional_headers=headers,
        open_timeout=CONNECT_TIMEOUT_S,
        close_timeout=2.0,
        ping_interval=15.0,
        ping_timeout=10.0,
        max_size=262144,
        max_queue=16,
    ) as ws:
        # Wait for session.begin or fatal error before allowing audio.
        first_raw = await asyncio.wait_for(ws.recv(), timeout=CONNECT_TIMEOUT_S)
        first = json.loads(first_raw)
        if first.get('event') == 'error':
            stream._fail(map_error(first.get('code'), first.get('message')))
            return
        if first.get('event') != 'session.begin':
            stream._fail('Unexpected response from speech service.')
            return
        stream._mark_ready()

        end_sent = asyncio.Event()

        async def sender():
            loop = asyncio.get_running_loop()
            while not stream._is_cancelled():
                remaining = stream.deadline - time.monotonic()
                if remaining <= 0:
                    stream._request_end('max_duration')
                    break
                if time.monotonic() - stream.last_activity > MAX_IDLE_S:
                    stream._request_end('idle_timeout', cancel=True)
                    break
                try:
                    item = await loop.run_in_executor(None, stream._pop_frame, min(0.15, max(0.02, remaining)))
                except queue.Empty:
                    if stream._is_stopping():
                        break
                    continue
                if item is None:
                    break
                payload = json.dumps({
                    'event': 'audio_input',
                    'audio': base64.b64encode(item).decode('ascii'),
                })
                await ws.send(payload)
            if not stream._is_cancelled():
                try:
                    await ws.send(json.dumps({'event': 'end'}))
                    end_sent.set()
                except Exception:
                    end_sent.set()

        async def receiver():
            try:
                while not stream._is_cancelled():
                    timeout = FLUSH_TIMEOUT_S if end_sent.is_set() else 0.5
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
                    except asyncio.TimeoutError:
                        if end_sent.is_set():
                            break
                        if stream._is_cancelled():
                            break
                        continue
                    msg = json.loads(raw)
                    ev = msg.get('event')
                    if ev == 'transcript.partial':
                        stream._push_transcript('partial', msg.get('utterance_idx', 0), msg.get('text', ''))
                    elif ev == 'transcript.final':
                        stream._push_transcript('final', msg.get('utterance_idx', 0), msg.get('text', ''))
                    elif ev == 'session.end':
                        dur = msg.get('audio_duration_s')
                        stream._mark_done(audio_duration_s=dur)
                        return
                    elif ev == 'error':
                        code = msg.get('code')
                        if msg.get('is_fatal'):
                            stream._fail(map_error(code, msg.get('message')))
                            return
                        if code == 'chunk_too_large':
                            continue
                        stream._push_notice(map_error(code, msg.get('message')))
            except ConnectionClosed as exc:
                if not stream._is_cancelled() and not stream._is_stopping():
                    stream._fail(map_close_error(exc.rcvd.code if exc.rcvd else None))
            except Exception:
                if not stream._is_cancelled() and not stream._is_stopping():
                    stream._fail('Live transcription disconnected. Type or try batch recording.')

        send_task = asyncio.create_task(sender())
        recv_task = asyncio.create_task(receiver())
        try:
            await send_task
            if stream._is_cancelled():
                recv_task.cancel()
                return
            try:
                await asyncio.wait_for(recv_task, timeout=FLUSH_TIMEOUT_S + 0.5)
            except asyncio.TimeoutError:
                recv_task.cancel()
        finally:
            for t in (send_task, recv_task):
                if not t.done():
                    t.cancel()
            await asyncio.gather(send_task, recv_task, return_exceptions=True)
            if not stream._is_done():
                stream._mark_done()


class LiveStream:
    """In-memory state for a single session-bound live dictation stream."""

    def __init__(self, sid, stream_id, language, runner=None, intent='adult_plan', role='adult', consent_kind='adult-send'):
        self.sid = sid
        self.stream_id = stream_id
        self.language = language
        self.intent = intent
        self.role = role
        self.consent_kind = consent_kind
        self.created = time.monotonic()
        self.deadline = self.created + MAX_DURATION_S
        self.last_activity = self.created
        self.next_seq = 0
        self.total_bytes = 0
        self._runner = runner or _default_ws_runner
        self._outbound = queue.Queue(maxsize=MAX_QUEUE_FRAMES)
        self._cond = threading.Condition()
        self._ready_ev = threading.Event()
        self._status = 'connecting'
        self._events = []
        self._event_seq = 0
        self._done = False
        self._cancelled = False
        self._stopping = False
        self._reason = None
        self._error = None
        self._ended_at = None
        self._audio_duration_s = None
        self._thread = None

    def start(self, api_key):
        self._thread = threading.Thread(target=self._run, args=(api_key,), daemon=True)
        self._thread.start()
        if not self._ready_ev.wait(timeout=CONNECT_TIMEOUT_S + 1.0):
            self._fail('Speech service connection timed out.')
            raise TimeoutError('Realtime connect timeout')
        with self._cond:
            if self._status == 'error':
                err = self._error or 'Realtime speech service unavailable.'
                raise RuntimeError(err)

    def _run(self, api_key):
        try:
            asyncio.run(self._runner(self, api_key))
        except TimeoutError:
            self._fail('Speech service connection timed out.')
        except Exception as exc:
            if not self._is_cancelled():
                status = getattr(getattr(exc, 'response', None), 'status_code', None)
                if status in (401, 403):
                    self._fail('Speech service authentication failed.')
                elif status == 429:
                    self._fail('Speech rate limit reached. Try again later.')
                elif not self._is_stopping():
                    self._fail('Unable to connect to live transcription.')
        finally:
            if not self._is_done():
                self._mark_done()
            self._ready_ev.set()

    def _pop_frame(self, timeout):
        return self._outbound.get(timeout=timeout)

    def _mark_ready(self):
        with self._cond:
            if self._cancelled or self._done:
                self._ready_ev.set()
                return
            self._status = 'ready'
            self._cond.notify_all()
        self._ready_ev.set()

    def _is_cancelled(self):
        with self._cond:
            return self._cancelled

    def _is_stopping(self):
        with self._cond:
            return self._stopping or self._cancelled or self._done

    def _is_done(self):
        with self._cond:
            return self._done

    def _append_event_locked(self, payload):
        self._event_seq += 1
        ev = {'id': self._event_seq, **payload}
        self._events.append(ev)
        if len(self._events) > MAX_EVENTS:
            del self._events[:len(self._events) - MAX_EVENTS]
        self._cond.notify_all()

    def _push_transcript(self, kind, utterance_idx, text):
        cleaned = clean_transcript(text)
        if not cleaned:
            return
        idx = utterance_idx if isinstance(utterance_idx, int) and utterance_idx >= 0 else 0
        with self._cond:
            if self._cancelled or self._done:
                return
            self._append_event_locked({'type': kind, 'utterance_idx': idx, 'text': cleaned})

    def _push_notice(self, message):
        with self._cond:
            if self._cancelled or self._done:
                return
            self._append_event_locked({'type': 'notice', 'message': str(message)[:200]})

    def _fail(self, message):
        with self._cond:
            if self._done:
                return
            self._status = 'error'
            self._error = str(message)[:200]
            self._reason = 'error'
            self._done = True
            self._ended_at = time.monotonic()
            self._drain_outbound_locked()
            self._cond.notify_all()
        self._ready_ev.set()

    def _mark_done(self, reason=None, audio_duration_s=None):
        with self._cond:
            if audio_duration_s is not None:
                try:
                    self._audio_duration_s = round(float(audio_duration_s), 2)
                except (TypeError, ValueError):
                    pass
            if self._done:
                return
            self._status = 'cancelled' if self._cancelled else 'done'
            if reason and not self._reason:
                self._reason = reason
            elif not self._reason:
                self._reason = 'ended'
            self._done = True
            self._ended_at = time.monotonic()
            self._drain_outbound_locked()
            self._cond.notify_all()

    def _drain_outbound_locked(self):
        while True:
            try:
                self._outbound.get_nowait()
            except queue.Empty:
                break

    def _request_end(self, reason, cancel=False):
        with self._cond:
            if self._done:
                return
            if not self._reason:
                self._reason = reason
            self._stopping = True
            if cancel:
                self._cancelled = True
                self._status = 'cancelled'
                self._events.clear()
                self._done = True
                self._ended_at = time.monotonic()
                self._drain_outbound_locked()
                self._cond.notify_all()
                return
            self._status = 'stopping'
            self._cond.notify_all()
        try:
            self._outbound.put_nowait(None)
        except queue.Full:
            pass

    def append(self, seq, chunk):
        if type(seq) is not int or seq < 0:
            raise ValueError('Invalid sequence number')
        if not isinstance(chunk, (bytes, bytearray)) or not (0 < len(chunk) <= MAX_CHUNK_BYTES) or len(chunk) % 2 != 0:
            raise ValueError('Invalid PCM chunk')
        now = time.monotonic()
        with self._cond:
            if self._cancelled or self._stopping or self._done or self._status != 'ready':
                raise ValueError('Stream is not accepting audio')
            if now >= self.deadline:
                self._stopping = True
                self._reason = 'max_duration'
                self._status = 'stopping'
                self._cond.notify_all()
                try:
                    self._outbound.put_nowait(None)
                except queue.Full:
                    pass
                return {'accepted': False, 'limit_reached': True, 'remaining_s': 0.0}
            if seq != self.next_seq:
                raise ValueError('Out-of-order audio chunk')
            if self.total_bytes + len(chunk) > MAX_TOTAL_BYTES:
                self._stopping = True
                self._reason = 'max_bytes'
                self._status = 'stopping'
                self._cond.notify_all()
                try:
                    self._outbound.put_nowait(None)
                except queue.Full:
                    pass
                return {'accepted': False, 'limit_reached': True, 'remaining_s': 0.0}
            try:
                self._outbound.put_nowait(bytes(chunk))
            except queue.Full:
                raise OverflowError('Audio buffer full')
            self.next_seq += 1
            self.total_bytes += len(chunk)
            self.last_activity = now
            remaining = max(0.0, self.deadline - now)
            return {'accepted': True, 'next_seq': self.next_seq, 'remaining_s': round(remaining, 1)}

    def poll(self, since=0, wait=True):
        if type(since) is not int or since < 0:
            raise ValueError('Invalid cursor')
        now = time.monotonic()
        with self._cond:
            self.last_activity = now
            if wait and not self._done and not any(ev['id'] > since for ev in self._events):
                self._cond.wait(timeout=POLL_WAIT_S)
            events = [ev for ev in self._events if ev['id'] > since]
            remaining = max(0.0, self.deadline - time.monotonic()) if not self._done else 0.0
            return {
                'status': self._status,
                'intent': self.intent,
                'role': self.role,
                'events': events,
                'cursor': self._event_seq,
                'done': self._done,
                'reason': self._reason,
                'error': self._error,
                'remaining_s': round(remaining, 1),
                'audio_duration_s': self._audio_duration_s,
            }

    def stop(self, cancel=False):
        self._request_end('cancelled' if cancel else 'client_stop', cancel=cancel)
        return self.poll(since=0, wait=False)

    def is_expired(self, now):
        with self._cond:
            if self._done:
                return self._ended_at is not None and (now - self._ended_at) > FINISHED_TTL_S
            if now > self.deadline + FLUSH_TIMEOUT_S + 2.0:
                return True
            if now - self.last_activity > MAX_IDLE_S + 1.0:
                return True
            return False

    def is_active(self):
        with self._cond:
            return not self._done


class RelayManager:
    """Thread-safe registry enforcing per-session and global limits."""

    def __init__(self, runner=None, max_global=MAX_GLOBAL_STREAMS, key_provider=None):
        self._lock = threading.Lock()
        self._streams = {}
        self._runner = runner
        self._max_global = max_global
        self._key_provider = key_provider

    def _get_key(self):
        if self._key_provider is not None:
            return self._key_provider()
        return os.getenv('SARVAM_API_KEY')

    def _reap_locked(self, now):
        stale = []
        for stream_id, stream in list(self._streams.items()):
            if stream.is_expired(now):
                stale.append(stream)
                del self._streams[stream_id]
        for stream in stale:
            stream._request_end('expired', cancel=True)

    @staticmethod
    def _validate_start_payload(data, consent_header):
        """Validate strict intent, role, and consent separation.

        - Adult Plan (legacy default):
            {'role': 'adult', 'consent': True, 'language': ...} + 'adult-send'
        - Call Pip (explicit intent='call_pip'):
            adult:   {'intent': 'call_pip', 'role': 'adult', 'consent': True, 'language': ...} + 'adult-send'
            student: {'intent': 'call_pip', 'role': 'student', 'consent': True, 'guardian_present': True, 'language': ...} + 'guardian-send'
        """
        voice.require(isinstance(data, dict))
        voice.require(consent_header in ALLOWED_CONSENT_HEADERS)
        lang = data.get('language')
        voice.require(lang in ALLOWED_LANGUAGES and data.get('consent') is True)
        if 'intent' not in data:
            voice.require(set(data) == {'role', 'consent', 'language'})
            voice.require(data['role'] == 'adult' and consent_header == 'adult-send')
            return 'adult_plan', 'adult', 'adult-send', lang
        intent = data['intent']
        voice.require(intent == 'call_pip')
        role = data.get('role')
        if role == 'adult':
            voice.require(set(data) == {'intent', 'role', 'consent', 'language'})
            voice.require(consent_header == 'adult-send')
            return 'call_pip', 'adult', 'adult-send', lang
        if role == 'student':
            voice.require(set(data) == {'intent', 'role', 'consent', 'guardian_present', 'language'})
            voice.require(data['guardian_present'] is True and consent_header == 'guardian-send')
            return 'call_pip', 'student', 'guardian-send', lang
        raise ValueError('Unsupported role')

    def start(self, store, sid, data, allow_live, consent_header):
        voice.require(allow_live)
        intent, role, consent_kind, language = self._validate_start_payload(data, consent_header)

        api_key = self._get_key()
        if not api_key or (self._runner is None and not has_websockets()):
            raise RuntimeError('Realtime transcription service is not configured.')

        now = time.monotonic()
        with self._lock:
            self._reap_locked(now)
            active_for_sid = sum(1 for st in self._streams.values() if st.sid == sid and st.is_active())
            if active_for_sid >= 1:
                raise OverflowError('Live dictation already active for this session.')
            active_global = sum(1 for st in self._streams.values() if st.is_active())
            if active_global >= self._max_global:
                raise OverflowError('Live dictation busy. Try again shortly.')
            stream_id = secrets.token_urlsafe(24)
            stream = LiveStream(
                sid,
                stream_id,
                language,
                runner=self._runner,
                intent=intent,
                role=role,
                consent_kind=consent_kind,
            )
            self._streams[stream_id] = stream

        try:
            with store.connect() as db:
                voice.require(db.execute('SELECT 1 FROM profiles WHERE s=?', (sid,)).fetchone())
                voice.reserve(db, int(time.time()))
            stream.start(api_key)
        except Exception:
            stream._request_end('start_failed', cancel=True)
            with self._lock:
                self._streams.pop(stream_id, None)
            raise

        return {
            'stream_id': stream_id,
            'status': 'ready',
            'intent': intent,
            'role': role,
            'model': MODEL,
            'sample_rate': SAMPLE_RATE,
            'max_duration_s': int(MAX_DURATION_S),
            'max_chunk_bytes': MAX_CHUNK_BYTES,
        }

    def _lookup(self, sid, stream_id):
        if not isinstance(sid, str) or not isinstance(stream_id, str) or not stream_id:
            raise KeyError('Unknown stream')
        now = time.monotonic()
        with self._lock:
            self._reap_locked(now)
            stream = self._streams.get(stream_id)
        if not stream or stream.sid != sid:
            raise KeyError('Unknown stream')
        return stream

    def append(self, sid, stream_id, seq, chunk, consent_header):
        stream = self._lookup(sid, stream_id)
        if consent_header != stream.consent_kind:
            raise PermissionError('Explicit matching consent required.')
        return stream.append(seq, chunk)

    def poll(self, sid, data):
        voice.require(isinstance(data, dict) and set(data) == {'stream_id', 'since'})
        stream = self._lookup(sid, data['stream_id'])
        return stream.poll(since=data['since'])

    def stop(self, sid, data):
        voice.require(isinstance(data, dict) and set(data) == {'stream_id', 'cancel'} and type(data['cancel']) is bool)
        stream = self._lookup(sid, data['stream_id'])
        result = stream.stop(cancel=data['cancel'])
        if data['cancel']:
            with self._lock:
                self._streams.pop(data['stream_id'], None)
        return result

    def drop_session(self, sid):
        if not sid:
            return
        with self._lock:
            targets = [k for k, st in self._streams.items() if st.sid == sid]
            removed = [self._streams.pop(k) for k in targets]
        for st in removed:
            st._request_end('session_deleted', cancel=True)

    def shutdown(self):
        with self._lock:
            removed = list(self._streams.values())
            self._streams.clear()
        for st in removed:
            st._request_end('shutdown', cancel=True)
