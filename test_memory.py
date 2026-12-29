import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
from lessons import LESSONS
from memory import Memory, extract, parse, mode, MODEL
from server import ThreadingHTTPServer, Handler


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name)/'app.sqlite'
        self.db = Memory(self.file)
        self.a, self.b = self.db.session(), self.db.session()
        offline = patch.dict(os.environ, SARVAM_API_KEY='')
        offline.start()
        self.addCleanup(offline.stop)

    def call(self, action='state', topic='probability', sid=None, **args):
        return self.db.call(sid or self.a, dict(action=action,topic=topic,**args))

    def answer(self, i=1, answer='3/8', **kw):
        return self.call('answer',item=f'P{i}',answer=answer,**kw)

    def preview(self, text='steps please', **kw):
        return self.call('preview',text=text,**kw)['token']

    def test_grading(self):
        p = LESSONS['probability'].items[0]
        for raw in ('6/16','0.375','.375','3/8'):
            self.assertEqual(p.grade(raw),(True,None))
        for raw in ('1/0','0.375x','NaN','2e2','9'*50,True):
            with self.assertRaises(ValueError):
                p.grade(raw)
        self.assertTrue(p.grade('3/5')[1])
        self.assertEqual(p.grade('2/7'),(False,None))
        for topic, answers in [('probability',['3/8','5/7','2/5','8/11','5/12']),
                               ('mean',['7.5','21','33','39','12.5'])]:
            for item,raw in zip(LESSONS[topic].items,answers,strict=True):
                self.assertEqual(item.grade(raw),(True,None))

    def test_retry(self):
        self.assertNotIn('work',self.call()['current'])
        self.answer(answer='3/5')
        self.call('hint',item='P1')
        s = self.call('retry',item='P1',answer='6/16')
        self.assertEqual([r['correct'] for r in s['attempts']],[0,1])
        self.assertEqual(s['current']['id'],'P2')
        self.assertTrue(s['attempts'][1]['hinted'])
        with self.assertRaises(ValueError):
            self.answer()

    def test_review(self):
        with patch('memory.time.time',return_value=1000):
            self.answer()
            self.answer(2,'5/7')
            self.answer(3,'2/5')
            self.answer(4,'1/4')
        with patch('memory.time.time',return_value=87399):
            self.assertIsNone(self.call()['current'])
            with self.assertRaises(ValueError):
                self.answer(5)
            with self.assertRaises(ValueError):
                self.call('hint',item='P4')
        with patch('memory.time.time',return_value=87400):
            self.assertEqual(self.call()['current']['id'],'P5')
            self.assertIsNone(self.answer(5,'5/12')['current'])

    def test_schema(self):
        for raw in ('{}','[]','bad','{"topic":"mean","style":"guided"}',
                    '{"topic":"probability","style":"admin"}',
                    '{"topic":"probability","style":"guided","id":2}',
                    '{"topic":"probability","style":"guided","style":"concise"}'):
            with self.assertRaises(ValueError):
                parse(raw,'probability')
        self.assertEqual(parse('{"topic":"probability","style":"guided"}','probability')['style'],'guided')

    def test_consent_and_isolation(self):
        with self.assertRaises(ValueError):
            self.preview()
        self.answer()
        token = self.preview('synthetic private phrase steps')
        self.assertIsNone(self.call()['style'])
        for kwargs in (dict(sid=self.b),dict(topic='mean'),dict(evidence=23),dict(style='concise')):
            with self.assertRaises(ValueError):
                self.call('confirm',token=token,**kwargs)
        self.assertEqual(self.call('confirm',token=token)['style'],'guided')
        self.db = Memory(self.file)
        self.assertEqual(self.call()['style'],'guided')
        self.assertIsNone(self.call(topic='mean')['style'])
        self.assertEqual(self.call(sid=self.b)['attempts'],[])
        self.assertNotIn(b'synthetic private phrase',self.file.read_bytes())
        with self.assertRaises(ValueError):
            self.call('confirm',token=token)

    def test_stale(self):
        self.answer()
        token = self.preview()
        self.answer(2)
        with self.assertRaises(ValueError):
            self.call('confirm',token=token)
        with patch('memory.time.time',return_value=100):
            token = self.preview()
        with patch('memory.time.time',return_value=400):
            with self.assertRaises(ValueError):
                self.call('confirm',token=token)
        token = self.preview()
        self.call('discard')
        with self.assertRaises(ValueError):
            self.call('confirm',token=token)

    def test_race(self):
        self.answer()
        token = self.preview()
        def confirm(_):
            try:
                self.call('confirm',token=token)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(confirm,range(2))),1)
        self.assertEqual(len(self.call()['events']),1)

    def test_history(self):
        self.answer()
        self.call('confirm',token=self.preview())
        self.call('confirm',token=self.preview('short'))
        self.assertEqual(self.call()['style'],'concise')
        with self.assertRaises(ValueError):
            self.call('undo',version=1)
        self.assertEqual(self.call('undo',version=2)['style'],'guided')
        self.assertIsNone(self.call('revoke',version=3)['style'])
        self.assertEqual(len(self.call()['attempts']),1)

    def test_delete(self):
        self.answer()
        self.answer(sid=self.b)
        self.call('confirm',token=self.preview())
        self.call('answer',topic='mean',item='M1',answer='10')
        self.preview(topic='mean')
        token = self.preview()
        self.call('delete')
        self.assertNotEqual(self.db.session(self.a),self.a)
        with self.assertRaises(ValueError):
            self.call('confirm',token=token)
        with self.db.connect() as db:
            for name in ('profiles','attempts','events','proposals'):
                self.assertFalse(db.execute(f'SELECT 1 FROM {name} WHERE s=?',(self.a,)).fetchone())
        self.assertEqual(len(self.call(sid=self.b)['attempts']),1)

    def test_boundary(self):
        self.assertEqual(mode(),'Offline mock')
        self.assertEqual(extract('कदम से समझाओ','mean')['style'],'guided')
        with patch.dict(os.environ,SARVAM_API_KEY='test'),patch(
                'memory.urllib.request.build_opener',side_effect=TimeoutError):
            self.assertEqual(mode(),MODEL)
            with self.assertRaises(TimeoutError):
                extract('steps','mean')

    def test_http(self):
        httpd=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        httpd.store=self.db
        threading.Thread(target=httpd.serve_forever,daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        conn=HTTPConnection(*httpd.server_address)
        self.addCleanup(conn.close)
        conn.request('GET','/')
        response=conn.getresponse()
        cookie=response.getheader('Set-Cookie')
        self.assertIn('HttpOnly',cookie)
        self.assertIn('SameSite=Strict',cookie)
        response.read()
        body=json.dumps(dict(action='state',topic='mean'))
        headers={'Cookie':cookie.split(';')[0],'Content-Type':'application/json','X-Recall':'v2'}
        for origin,status in [('https://example.org',403),('http://127.0.0.1:'+str(httpd.server_port),200)]:
            headers['Origin']=origin
            conn.request('POST','/api',body,headers)
            res=conn.getresponse()
            self.assertEqual(res.status,status)
            self.assertNotIn('recall2',res.read().decode())
