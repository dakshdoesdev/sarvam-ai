import os
import tempfile
import unittest
from unittest.mock import patch

from benchmark import compare
from memory import Memory, MODEL, parse
from server import handle, mode


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = folder.name + '/test.sqlite'
        self.db = Memory(self.path)
        offline = patch.dict(os.environ, SARVAM_API_KEY='')
        offline.start()
        self.addCleanup(offline.stop)

    def call(self, action, user='a', **args):
        return handle(self.db, dict(user=user, action=action, **args))

    def save(self, level):
        event = self.call('preview', text='probability ' + level)
        return self.call('confirm', token=event['token'])

    def test_scenario(self):
        for events in (['basics'], ['basics', 'advanced'], ['advanced', 'basics']):
            self.assertEqual(compare(events), {
                'off': [], 'append-only': events, 'versioned': events[-1:]})
        self.save('basics')
        self.save('advanced')
        self.assertEqual(Memory(self.path).current('a'), 'advanced')
        self.assertEqual(self.call('undo', version=2)['current'], 'basics')
        self.assertIsNone(self.call('revoke', version=3)['current'])
        self.assertEqual(len(self.db.history('a')), 4)

    def test_isolation(self):
        self.save('basics')
        self.assertEqual(self.call('state', user='b')['history'], [])
        with self.assertRaises(ValueError):
            self.call('state', user='../a')

    def test_approval(self):
        token = self.call('preview', text='probability basics')['token']
        self.assertIsNone(self.db.current('a'))
        with self.assertRaises((ValueError, KeyError)):
            self.call('confirm', user='b', token=token)
        with self.assertRaises(ValueError):
            self.call('confirm', token='fake')
        self.call('confirm', token=token, level='advanced')
        self.assertEqual(self.db.current('a'), 'basics')
        with self.assertRaises(KeyError):
            self.call('confirm', token=token)

    def test_stale(self):
        self.save('advanced')
        token = self.call('preview', text='probability basics')['token']
        self.call('revoke', version=1)
        with self.assertRaises(ValueError):
            self.call('confirm', token=token)

    def test_untrusted(self):
        for raw in ('[]', '{}', 'bad', '{"topic":"probability","level":"admin"}',
                    '{"topic":"probability","level":"advanced","user":"b"}',
                    '{"topic":"probability","level":"advanced","level":"basics"}'):
            with self.assertRaises(ValueError):
                parse(raw)

    def test_mode(self):
        self.assertEqual(mode(), 'Offline mock')
        with patch.dict(os.environ, SARVAM_API_KEY='test'), patch(
                'memory.urllib.request.build_opener', side_effect=TimeoutError):
            self.assertEqual(mode(), MODEL)
            with self.assertRaises(TimeoutError):
                self.call('preview', text='probability basics')
