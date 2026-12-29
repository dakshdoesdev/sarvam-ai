import unittest
from unittest.mock import patch
import test_memory
import lessons
import memory


class Trail(unittest.TestCase):
    setUp = test_memory.Tests.setUp
    call = test_memory.Tests.call
    answer = test_memory.Tests.answer

    def test_guard(self):
        for action,item in [('hint','P1'),('reveal','P1'),('coach','P1'),('answer','P2')]:
            with self.assertRaises(ValueError):
                self.call(action,item=item,**({'answer':'0'} if action=='answer' else {}))
        self.assertFalse(self.call()['attempts'])
        self.assertNotIn('answer',self.call()['current'])
        a=self.answer(answer='3/5')['attempts'][0]
        self.assertIsNone(a['work'])
        self.assertFalse(a['hint'])
        self.assertEqual(self.call('hint',item='P1')['attempts'][0]['hinted'],1)
        s=self.call('hint',item='P1')
        self.assertEqual(s['attempts'][0]['hinted'],2)
        self.assertNotIn('3/8',s['attempts'][0]['hint'])
        self.assertTrue(self.call('reveal',item='P1')['attempts'][0]['work'])
        with self.assertRaises(ValueError):
            self.call('retry',item='P1',answer='3/8')

    def test_fresh(self):
        self.answer()
        self.answer(2,'5/7')
        s=self.answer(3,'2/5')
        self.assertIn('marbles',s['current']['prompt'])
        with patch('memory.time.time',return_value=500):
            s=self.answer(4,'8/11')
        self.assertNotIn('cards',str(s))
        self.assertIsNone(s['current'])
        with patch('memory.time.time',return_value=86900):
            self.assertIn('cards',self.call()['current']['prompt'])
        with self.assertRaises(ValueError):
            self.call('hint',item='P4')

    def test_choices(self):
        for lesson in lessons.LESSONS.values():
            for q in lesson.items[:3]:
                choices=lessons.CHOICES[q.id]
                self.assertEqual(len(set(map(lessons.F,choices))),4)
                self.assertEqual(sum(q.grade(v)[0] for v in choices),1)

    def test_coach(self):
        self.answer(answer='0')
        self.call('hint',item='P1')
        with patch.dict(memory.os.environ,SARVAM_API_KEY='test'):
            for bad in ('{"choice":"P2a"}','{"choice":"P1a","answer":"3/8"}','[]'):
                with patch('memory.complete',return_value=bad),self.assertRaises(ValueError):
                    self.call('coach',item='P1')
            with patch('memory.complete',side_effect=TimeoutError),self.assertRaises(TimeoutError):
                self.call('coach',item='P1')
            with patch('memory.complete',return_value='{"choice":"P1a"}') as api:
                state=self.call('coach',item='P1')
                self.assertNotIn(self.a,str(api.call_args))
                self.assertIn('green',state['attempts'][0]['hint'])

    def test_stale_clue(self):
        self.answer(answer='0')
        self.call('hint',item='P1')
        def changed(*_):
            self.call('reveal',item='P1')
            return '{"choice":"P1a"}'
        with patch.dict(memory.os.environ,SARVAM_API_KEY='test'),patch('memory.complete',side_effect=changed):
            with self.assertRaises(ValueError):
                self.call('coach',item='P1')
        self.assertFalse(self.call()['attempts'][0]['selected'])

    def test_legacy_prompts(self):
        for i in range(1,5):
            self.answer(i)
        with self.db.connect() as db:
            db.execute('DELETE FROM trail')
        old=self.call()['attempts'][-1]
        self.assertTrue(old['legacy'])
        self.assertIn('spinner',old['prompt'])

    def test_both_topics(self):
        for topic in ('probability','mean'):
            for i,item in enumerate(lessons.LESSONS[topic].items):
                with patch('memory.time.time',return_value=10 if i<4 else 86410):
                    s=self.call('answer',topic=topic,item=item.id,answer=str(item.answer))
                    self.assertEqual(len(s['attempts']),i+1)
                    self.assertTrue(s['attempts'][-1]['correct'])
            self.assertIsNone(s['current'])
        self.call('delete')
        with self.db.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM trail').fetchone()[0],0)
