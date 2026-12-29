import base64
import os
import struct
import json
import unittest
from unittest.mock import patch
import test_memory
import voice

sample='10 minutes probability, 5 minutes grouped mean; visual example then two no-hint questions; optional tomorrow review'


def wav(n=32000):
    return struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',n+36,b'WAVE',b'fmt ',16,1,1,16000,32000,2,16,b'data',n)+bytes(n)


class Voice(unittest.TestCase):
    setUp=test_memory.Tests.setUp
    call=test_memory.Tests.call
    answer=test_memory.Tests.answer

    def endpoint(self,action,sid=None,live=False,**kwargs):
        return voice.handle(self.db,sid or self.a,dict(action=action,**kwargs),live)

    def test_consent(self):
        data={'action':'listen','audio':wav(),'language':'en-IN','consent':True}
        with patch.dict(os.environ,SARVAM_API_KEY='test'), patch('voice.provider',return_value={'transcript':'  probability\n\x00 '}) as provider:
            for kwargs in [dict(live=False),dict(live=True,consent=False),dict(live=True,language='xx'),dict(live=True,sid='unknown')]:
                with self.assertRaises(ValueError):
                    self.endpoint(**{**data,**kwargs})
            provider.assert_not_called()
            self.assertEqual(self.endpoint(**data,live=True),dict(transcript='probability'))
            self.assertEqual(provider.call_count,1)
        self.assertNotIn(b'probability',self.file.read_bytes())
        self.assertFalse(self.call()['attempts'])

    def test_format(self):
        voice.validate_wav(wav(960000))
        for raw in [b'bad',wav(4000),wav(960002),wav(9999),wav()+b'junk',wav().replace(b'WAVE',b'WEBM')]:
            with self.assertRaises(ValueError):
                voice.validate_wav(raw)

    def test_budget(self):
        with self.db.connect() as db:
            for t in (0,61,122):
                for _ in range(4):
                    voice.reserve(db,t)
                with self.assertRaises(OverflowError):
                    voice.reserve(db,t)
            with self.assertRaises(OverflowError):
                voice.reserve(db,200)
            voice.reserve(db,86401)

    def test_study(self):
        for text in ['algebra','physics','probability and chemistry','probability and mean','<script>']:
            with self.assertRaises(ValueError):
                self.endpoint('study',text=text)
        self.assertEqual(self.endpoint('study',text='प्रायिकता')['topic'],'probability')
        self.assertEqual(self.endpoint('study',text='next hint')['intent'],'hint')
        self.assertIsNone(self.call()['plan']['value'])
        with self.assertRaises(ValueError):
            self.endpoint('speak',live=True,line='arbitrary',consent=True)

    def test_tts_v4_params(self):
        fake_wav=struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',36+4800,b'WAVE',b'fmt ',16,1,1,24000,48000,2,16,b'data',4800)+bytes(4800)
        encoded=base64.b64encode(fake_wav).decode()
        with patch.dict(os.environ,SARVAM_API_KEY='test'), patch('voice.provider',return_value={'audios':[encoded]}) as provider:
            for kwargs in [dict(live=False,consent=True),dict(live=True,consent=False),dict(live=True,consent=True,sid='unknown')]:
                with self.assertRaises(ValueError):
                    self.endpoint('speak',line='probability',**kwargs)
            provider.assert_not_called()
            res=self.endpoint('speak',live=True,consent=True,line='probability')
            self.assertEqual(provider.call_count,1)
            endpoint,body,mime=provider.call_args.args
            self.assertEqual(endpoint,'text-to-speech')
            self.assertEqual(mime,'application/json')
            payload=json.loads(body.decode())
            self.assertEqual(payload,{
                'text':voice.LINES['probability'],
                'model':'bulbul:v4-flash',
                'language_code':'en-IN',
                'speaker':'ritu_en_edtech',
                'output_audio_codec':'wav',
                'speech_sample_rate':24000,
                'pace':0.97,
            })
            self.assertEqual(res['mime'],'audio/wav')
            self.assertEqual(res['caption'],voice.LINES['probability'])
            self.assertEqual(base64.b64decode(res['audio']),fake_wav)
        # Ensure API key is never returned in payload or written to SQLite.
        self.assertNotIn('test',json.dumps(res))
        self.assertNotIn(b'test',self.file.read_bytes())

    def test_planning(self):
        d=self.endpoint('preview',role='adult',text=sample)
        self.assertIsNone(self.call()['plan']['value'])
        self.assertEqual([b['minutes'] for b in d['value']['blocks']],[10,5])
        self.assertEqual([b['assigned'] for b in d['value']['blocks']],[1,1])
        for change in [dict(role='student'),dict(approved=False),dict(sid=self.b),dict(approved=1)]:
            with self.assertRaises(ValueError):
                self.endpoint('confirm',**{**dict(token=d['token'],role='adult',approved=True),**change})
        s=self.endpoint('confirm',role='adult',token=d['token'],approved=True)
        self.assertTrue(s['value']['independent'])
        self.assertTrue(s['value']['review'])
        self.assertEqual(self.call()['attempts'],[])
        self.assertEqual(self.call()['events'],[])
        self.assertEqual(self.call(sid=self.b)['plan']['version'],0)
        with self.assertRaises(ValueError):
            self.endpoint('confirm',role='adult',token=d['token'],approved=True)
        self.answer(answer='3/5')
        with self.assertRaises(ValueError):
            self.call('hint',item='P1')
        self.endpoint('undo',role='adult',version=1)
        self.assertIsNone(self.call()['plan']['value'])
        self.call('hint',item='P1')
        self.endpoint('reset',role='adult',version=2)
        self.call('delete')
        with self.db.connect() as db:
            self.assertEqual(db.execute('select count(*) from plans').fetchone()[0],0)

    def test_stale(self):
        with self.assertRaises(ValueError):
            self.endpoint('preview',role='adult',text='probability ten questions')
        with self.assertRaises(ValueError):
            self.endpoint('preview',role='adult',text='algebra 10 minutes')
        p2=self.endpoint('preview',role='adult',text='probability for 12 minutes, grouped mean for 7 minutes; concise 2 questions')
        self.assertEqual([b['minutes'] for b in p2['value']['blocks']],[12,7])
        self.assertEqual(p2['value']['style'],'concise')
        p3=self.endpoint('preview',role='adult',text='probability 15 min, 5 min grouped mean')
        self.assertEqual([b['minutes'] for b in p3['value']['blocks']],[15,5])
        d=self.endpoint('preview',role='adult',text='mean 2 puzzles')
        with patch('voice.time.time',return_value=10**11),self.assertRaises(ValueError):
            self.endpoint('confirm',role='adult',token=d['token'],approved=True)
        self.call('answer',topic='mean',item='M1',answer='10')
        with self.assertRaises(ValueError):
            self.endpoint('confirm',role='adult',token=d['token'],approved=True)

    def test_https_boundary(self):
        from server import ThreadingHTTPServer, Handler
        from http.client import HTTPConnection
        from threading import Thread
        app=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        app.tls_proxy=True
        app.owner='test@example.invalid'
        app.public_host='test.example.invalid'
        app.store=self.db
        Thread(target=app.serve_forever,daemon=True).start()
        self.addCleanup(app.server_close)
        self.addCleanup(app.shutdown)
        conn=HTTPConnection(*app.server_address)
        self.addCleanup(conn.close)
        headers={'Host':app.public_host,'Tailscale-User-Login':app.owner}
        conn.request('GET','/',headers=headers)
        response=conn.getresponse()
        self.assertEqual(response.status,200)
        cookie=response.getheader('Set-Cookie')
        self.assertIn('__Host-recallvoice',cookie)
        self.assertIn('Secure',cookie)
        response.read()
        headers.update({'X-Recall':'v2','Content-Type':'application/json','Cookie':cookie.split(';')[0],
                        'Origin':'https://'+app.public_host})
        for override,code in [({},200),({'Host':'other'},403),({'Origin':'http://'+app.public_host},403),
                              ({'Tailscale-User-Login':'other'},403),({'X-Recall':'bad'},403)]:
            conn.request('POST','/voice',json.dumps(dict(action='study',text='probability')),headers={**headers,**override})
            r=conn.getresponse()
            self.assertEqual(r.status,code)
            r.read()
        # Duplicate X-Recall header must be rejected.
        conn.putrequest('POST','/voice')
        for k,v in headers.items():
            conn.putheader(k,v)
        conn.putheader('X-Recall','v2')
        body=json.dumps(dict(action='study',text='probability')).encode()
        conn.putheader('Content-Length',str(len(body)))
        conn.endheaders(body)
        r=conn.getresponse()
        self.assertEqual(r.status,403)
        r.read()
        # Non-HTTPS owner proxy must always reject live /listen.
        mock_app=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        mock_app.tls_proxy=False
        mock_app.owner='test@example.invalid'
        mock_app.public_host='test.example.invalid:8766'
        mock_app.store=self.db
        Thread(target=mock_app.serve_forever,daemon=True).start()
        self.addCleanup(mock_app.server_close)
        self.addCleanup(mock_app.shutdown)
        mconn=HTTPConnection(*mock_app.server_address)
        self.addCleanup(mconn.close)
        blob=wav()
        mheaders={'Host':mock_app.public_host,'Tailscale-User-Login':mock_app.owner,
                  'Origin':'http://'+mock_app.public_host,'X-Recall':'v2',
                  'Content-Type':'audio/wav','X-Voice-Consent':'adult-send','X-Language':'en-IN',
                  'Content-Length':str(len(blob))}
        mconn.request('POST','/listen',blob,headers=mheaders)
        r=mconn.getresponse()
        self.assertEqual(r.status,400)
        r.read()
        # Live HTTPS /listen without X-Voice-Consent must be rejected.
        lheaders={'Host':app.public_host,'Tailscale-User-Login':app.owner,
                  'Origin':'https://'+app.public_host,'X-Recall':'v2',
                  'Content-Type':'audio/wav','X-Language':'en-IN',
                  'Content-Length':str(len(blob))}
        conn.request('POST','/listen',blob,headers=lheaders)
        r=conn.getresponse()
        self.assertEqual(r.status,400)
        r.read()
