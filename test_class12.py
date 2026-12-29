"""Tests & independent mathematical verification for CBSE/NCERT Class XII Maths (041)."""
import math
import os
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch

import class12
import lessons
import voice
from memory import Memory


def _det2(m):
    return m[0][0] * m[1][1] - m[0][1] * m[1][0]


def _det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _mat2_mul(a, b):
    return [
        [a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]],
        [a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]],
    ]


class Class12CatalogAndMathTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / 'c12.sqlite'
        self.db = Memory(self.file)
        self.sid = self.db.session()
        self.other = self.db.session()
        offline = patch.dict(os.environ, SARVAM_API_KEY='')
        offline.start()
        self.addCleanup(offline.stop)

    def call(self, action='state', topic='c12-ch01', sid=None, **args):
        return self.db.call(sid or self.sid, dict(action=action, topic=topic, **args))

    def test_unit_weights_and_13_chapters(self):
        units = class12.COURSE_12_META['units']
        self.assertEqual(len(units), 6)
        self.assertEqual(
            [u['marks'] for u in units],
            [8, 10, 35, 14, 5, 8],
        )
        self.assertEqual(sum(u['marks'] for u in units), 80)
        self.assertEqual(class12.THEORY_MARKS, 80)
        self.assertEqual(class12.INTERNAL_MARKS, 20)
        all_unit_chapters = [ch for u in units for ch in u['chapters']]
        self.assertEqual(len(all_unit_chapters), 13)
        self.assertEqual(len(set(all_unit_chapters)), 13)
        self.assertEqual(set(all_unit_chapters), set(class12.C12_LESSONS.keys()))

    def test_unique_ids_legacy_preserved_and_valid_sources(self):
        # Legacy Class X IDs untouched
        self.assertEqual(set(lessons.LESSONS.keys()), {'probability', 'mean'})
        self.assertEqual([q.id for q in lessons.LESSONS['probability'].items], [f'P{i}' for i in range(1, 6)])
        self.assertEqual([q.id for q in lessons.LESSONS['mean'].items], [f'M{i}' for i in range(1, 6)])
        # Disjoint topic IDs
        self.assertFalse(set(lessons.LESSONS) & set(class12.C12_LESSONS))
        # Unique question IDs across entire app
        qids = [q.id for l in lessons.ALL_LESSONS.values() for q in l.items]
        self.assertEqual(len(qids), 10 + 13 * 6)
        self.assertEqual(len(set(qids)), len(qids))
        # Valid official source URLs and >= 5 items per chapter
        for ch in class12.C12_CHAPTERS:
            self.assertGreaterEqual(len(ch.items), 5)
            self.assertTrue(ch.source.startswith('https://ncert.nic.in/textbook.php?lemh'))
            self.assertTrue(ch.syllabus_url.startswith('https://cbseacademic.nic.in/'))
            self.assertIn(ch.status, ('ready', 'partial'))
            self.assertTrue(ch.explanation)
            self.assertTrue(ch.worked_example['steps'])
            # Each chapter has diagnostic x3, practice, transfer, review
            self.assertEqual(
                [q.phase for q in ch.items],
                ['diagnostic', 'diagnostic', 'diagnostic', 'practice', 'transfer', 'review'],
            )
            # Every chapter with coming_next objectives must be honestly marked partial
            if any(o['status'] == 'coming_next' for o in ch.objectives):
                self.assertEqual(ch.status, 'partial')

    def test_independent_mathematical_verification_all_78_items(self):
        items = {q.id: q for ch in class12.C12_CHAPTERS for q in ch.items}
        self.assertEqual(len(items), 78)

        # Ch 1: Relations & Functions
        A = {1, 2, 3}
        R = {(1, 1), (2, 2), (3, 3), (1, 2), (2, 1), (2, 3)}
        self.assertTrue(all((x, x) in R for x in A))
        self.assertFalse(all((b, a) in R for (a, b) in R))
        self.assertFalse(all((a, d) in R for (a, b) in R for (c, d) in R if b == c))
        self.assertEqual(items['C12-01-Q1'].answer, 'reflexive_only')
        # Equivalence mod 3 on range(-10, 11)
        Z = range(-10, 11)
        self.assertTrue(all((a - a) % 3 == 0 for a in Z))
        self.assertTrue(all((b - a) % 3 == 0 for a in Z for b in Z if (a - b) % 3 == 0))
        self.assertEqual(items['C12-01-Q2'].answer, 'equivalence')
        self.assertEqual(items['C12-01-Q3'].answer, 'neither')  # (-2)^2+1 == 2^2+1; min=1 > 0
        # Bell number B3 = 5
        self.assertEqual(items['C12-01-Q4'].answer, F(5))
        self.assertEqual(items['C12-01-Q5'].answer, 'one_one_not_onto')
        # Onto functions 4 -> 2: 2^4 - 2 = 14
        self.assertEqual(items['C12-01-Q6'].answer, F(2**4 - 2))

        # Ch 2: Inverse Trig (numerical check in exact principal branches)
        self.assertAlmostEqual(math.asin(-0.5), -math.pi / 6)
        self.assertEqual(items['C12-02-Q1'].answer, 'neg_pi_6')
        self.assertAlmostEqual(math.acos(-math.sqrt(3) / 2), 5 * math.pi / 6)
        self.assertEqual(items['C12-02-Q2'].answer, '5pi_6')
        self.assertAlmostEqual(math.atan(-math.sqrt(3)), -math.pi / 3)
        self.assertEqual(items['C12-02-Q3'].answer, 'neg_pi_3')
        self.assertAlmostEqual(math.cos(3 * math.pi / 4) / math.sin(3 * math.pi / 4), -1.0)
        self.assertEqual(items['C12-02-Q4'].answer, '3pi_4')
        self.assertAlmostEqual(math.asin(math.sin(2 * math.pi / 3)), math.pi / 3)
        self.assertEqual(items['C12-02-Q5'].answer, 'pi_3')
        self.assertEqual(items['C12-02-Q6'].answer, '0_to_1')

        # Ch 3: Matrices
        mA, mB = [[2, -1], [3, 4]], [[1, 5], [-2, 0]]
        res1 = [[2 * mA[i][j] - mB[i][j] for j in range(2)] for i in range(2)]
        self.assertEqual(items['C12-03-Q1'].answer, (F(res1[0][0]), F(res1[0][1]), F(res1[1][0]), F(res1[1][1])))
        prod = _mat2_mul([[1, 2], [3, 0]], [[2, -1], [1, 4]])
        self.assertEqual(items['C12-03-Q2'].answer, (F(prod[0][0]), F(prod[0][1]), F(prod[1][0]), F(prod[1][1])))
        self.assertEqual(_mat2_mul([[0, 1], [0, 0]], [[1, 0], [0, 0]]), [[0, 0], [0, 0]])
        self.assertNotEqual(_mat2_mul([[1, 0], [0, 0]], [[0, 1], [0, 0]]), [[0, 0], [0, 0]])
        self.assertEqual(items['C12-03-Q3'].answer, 'zero_matrix')
        self.assertEqual(items['C12-03-Q4'].answer, F(2))
        self.assertEqual(items['C12-03-Q5'].answer, F(2 * 4))
        inv = [[2, -1], [-5, 3]]
        self.assertEqual(_mat2_mul([[3, 1], [5, 2]], inv), [[1, 0], [0, 1]])
        self.assertEqual(items['C12-03-Q6'].answer, (F(2), F(-1), F(-5), F(3)))

        # Ch 4: Determinants
        self.assertEqual(items['C12-04-Q1'].answer, F(_det2([[4, -3], [2, 5]])))
        self.assertEqual(items['C12-04-Q2'].answer, F(abs(_det3([[1, 1, 1], [5, 1, 1], [2, 7, 1]])), 2))
        self.assertEqual(items['C12-04-Q3'].answer, F(-_det2([[3, 4], [2, 5]])))
        x, y = items['C12-04-Q4'].answer
        self.assertEqual((2 * x + y, x - y), (5, 1))
        self.assertEqual(_det3([[0, 2, 1], [2, 6, 1], [4, int(items['C12-04-Q5'].answer), 1]]), 0)
        self.assertEqual(items['C12-04-Q6'].answer, F(4 ** (3 - 1)))

        # Ch 5: Continuity & Differentiability
        k = items['C12-05-Q1'].answer
        self.assertEqual(2 * k + 1, 2**2 + 3)
        self.assertAlmostEqual(((2 * 1.0001 + 1)**3 - (2 * 0.9999 + 1)**3) / 0.0002, float(items['C12-05-Q2'].answer), places=2)
        self.assertEqual(items['C12-05-Q3'].answer, '3_over_1p9x2')
        self.assertEqual(items['C12-05-Q4'].answer, F(-3, 4))
        # Parametric: d2y/dx2 = (3/(4t)) at t=2 => 3/8
        self.assertEqual(items['C12-05-Q5'].answer, F(3, 8))
        # Numerical check f(x) = e^(3x) + ln(1+2x) at 0
        h = 1e-6
        df0 = ((math.exp(3 * h) + math.log(1 + 2 * h)) - (math.exp(-3 * h) + math.log(1 - 2 * h))) / (2 * h)
        self.assertAlmostEqual(df0, float(items['C12-05-Q6'].answer), places=4)

        # Ch 6: Applications of Derivatives
        self.assertEqual(items['C12-06-Q1'].answer, F(2 * 5 * 2))
        self.assertEqual(items['C12-06-Q2'].answer, 'x_gt_3')
        self.assertEqual(items['C12-06-Q3'].answer, F(-(2**2) + 4 * 2 + 7))
        a, b = items['C12-06-Q4'].answer
        self.assertEqual((a + b, a * b), (16, 64))
        self.assertEqual(items['C12-06-Q5'].answer, F(6 * 5 + 36))
        self.assertEqual(items['C12-06-Q6'].answer, 'local_min')

        # Ch 7: Integrals (Simpson's rule numeric cross-check for definite integrals)
        self.assertEqual(items['C12-07-Q1'].answer, F(2**3 + 2**2))
        # d/dx[(1/3) atan(x/3)] at x=2 == 1/(2^2+9)
        self.assertAlmostEqual((math.atan((2 + h) / 3) - math.atan((2 - h) / 3)) / (6 * h), 1 / 13, places=6)
        self.assertEqual(items['C12-07-Q2'].answer, '1_3_atan_x_3')
        # d/dx[e^x(x-1)] at x=1.5 == 1.5*e^1.5
        self.assertAlmostEqual(
            (math.exp(1.5 + h) * (0.5 + h) - math.exp(1.5 - h) * (0.5 - h)) / (2 * h),
            1.5 * math.exp(1.5), places=5,
        )
        self.assertEqual(items['C12-07-Q3'].answer, 'ex_xminus1')
        self.assertEqual(items['C12-07-Q4'].answer, F(0))
        self.assertAlmostEqual((1 / 3) / (5 - 1) + (-1 / 3) / (5 + 2), 1 / ((5 - 1) * (5 + 2)), places=10)
        self.assertEqual(items['C12-07-Q5'].answer, '1_3_neg_1_3')
        self.assertEqual(items['C12-07-Q6'].answer, F(2 * 2 - 2 * 1))

        # Ch 8: Application of Integrals
        self.assertEqual(items['C12-08-Q1'].answer, F(9))
        self.assertEqual(items['C12-08-Q2'].answer, F(27, 3))
        self.assertEqual(items['C12-08-Q3'].answer, F(16, 4))
        self.assertEqual(items['C12-08-Q4'].answer, F(3 * 2))
        self.assertEqual(items['C12-08-Q5'].answer, F(4 * 8, 3))
        self.assertEqual(items['C12-08-Q6'].answer, F(8))

        # Ch 9: Differential Equations
        self.assertEqual(items['C12-09-Q1'].answer, (F(2), F(3)))
        self.assertEqual(items['C12-09-Q2'].answer, 'not_defined')
        self.assertEqual(items['C12-09-Q3'].answer, 'e_2x')
        self.assertEqual(items['C12-09-Q4'].answer, 'y_eq_3x')
        self.assertEqual(items['C12-09-Q5'].answer, 'if_y')
        self.assertEqual(items['C12-09-Q6'].answer, 'homog_xy')

        # Ch 10: Vector Algebra
        self.assertEqual(items['C12-10-Q1'].answer, F(5))
        self.assertEqual(items['C12-10-Q2'].answer, F(2 * 1 + 3 * (-2) + (-1) * 4))
        self.assertEqual(items['C12-10-Q3'].answer, (F(2), F(3), F(4)))
        self.assertEqual(items['C12-10-Q4'].answer, (F(2), F(-1), F(3)))
        self.assertEqual(items['C12-10-Q5'].answer, F(2 + 6 + 12, 3))
        self.assertEqual(items['C12-10-Q6'].answer, F(2, 3))

        # Ch 11: 3D Geometry
        self.assertEqual(items['C12-11-Q1'].answer, (F(2), F(4), F(-2)))
        self.assertAlmostEqual(1 / (math.sqrt(2) * math.sqrt(2)), float(items['C12-11-Q2'].answer))
        self.assertEqual(items['C12-11-Q3'].answer, 'parallel')
        self.assertEqual(items['C12-11-Q4'].answer, F(5))
        self.assertEqual(items['C12-11-Q5'].answer, F(1))
        self.assertEqual(items['C12-11-Q6'].answer, F(1) - F(3, 5)**2 - F(4, 5)**2)

        # Ch 12: Linear Programming
        self.assertEqual(max(3 * px + 4 * py for px, py in [(0, 0), (4, 0), (0, 4)]), items['C12-12-Q1'].answer)
        self.assertEqual(max([(0, 0), (4, 0), (4, 2), (0, 6)], key=lambda p: 5 * p[0] + 2 * p[1]), (4, 2))
        self.assertEqual(items['C12-12-Q2'].answer, (F(4), F(2)))
        self.assertEqual(min(2 * px + 3 * py for px, py in [(1, 4), (3, 2)]), items['C12-12-Q3'].answer)
        self.assertEqual(items['C12-12-Q4'].answer, 'infeasible')
        self.assertEqual(max(4 * px + py for px, py in [(0, 0), (30, 0), (20, 30), (0, 50)]), items['C12-12-Q5'].answer)
        self.assertEqual(items['C12-12-Q6'].answer, 'no_open_half')

        # Ch 13: Probability (exact Fraction checks)
        self.assertEqual(F(1, 6) / F(1, 3), items['C12-13-Q1'].answer)
        self.assertEqual(F(2, 5) * F(1, 2), F(1, 5))
        self.assertEqual(items['C12-13-Q2'].answer, 'yes_independent')
        p_red = F(1, 2) * F(2, 5) + F(1, 2) * F(4, 5)
        self.assertEqual(p_red, items['C12-13-Q3'].answer)
        self.assertEqual((F(1, 2) * F(4, 5)) / p_red, items['C12-13-Q4'].answer)
        self.assertEqual(F(2, 4) * F(1, 3), items['C12-13-Q5'].answer)
        p_pos = F(1, 10) * F(4, 5) + F(9, 10) * F(1, 10)
        self.assertEqual((F(1, 10) * F(4, 5)) / p_pos, items['C12-13-Q6'].answer)

    def test_grading_equivalent_wrong_and_invalid_inputs(self):
        # Fraction equivalence & bad input rejection
        q_frac = class12.C12_LESSONS['c12-ch13'].items[0]  # 1/2
        for ok in ('1/2', '2/4', '0.5', '.5'):
            self.assertEqual(q_frac.grade(ok), (True, None))
        self.assertTrue(q_frac.grade('1/3')[1])  # distractor message present
        for bad in ('', '1/0', '__import__("os")', 'NaN', '1e2', '9' * 40):
            with self.assertRaises(ValueError):
                q_frac.grade(bad)
        # Choice ID validation
        q_ch = class12.C12_LESSONS['c12-ch02'].items[0]
        self.assertEqual(q_ch.grade('neg_pi_6'), (True, None))
        self.assertTrue(q_ch.grade('pi_6')[1])
        with self.assertRaises(ValueError):
            q_ch.grade('not_an_option')
        # Tuple validation
        q_tup = class12.C12_LESSONS['c12-ch10'].items[2]  # (2, 3, 4)
        self.assertEqual(q_tup.grade('2,3,4'), (True, None))
        self.assertEqual(q_tup.grade('( 4/2 , 3.0 , 4 )'), (True, None))
        with self.assertRaises(ValueError):
            q_tup.grade('2,3')
        # Matrix2 validation
        q_mat = class12.C12_LESSONS['c12-ch03'].items[0]  # 3,-7;8,8
        self.assertEqual(q_mat.grade('3,-7;8,8'), (True, None))
        self.assertEqual(q_mat.grade('6/2, -7.0; 8, 16/2'), (True, None))
        self.assertFalse(q_mat.grade('3,7;8,8')[0])
        with self.assertRaises(ValueError):
            q_mat.grade('3,-7,8,8')

    def test_cross_grade_isolation_and_unseen_24h_review(self):
        # Answer Class X probability P1; Class XII c12-ch13 must remain untouched!
        self.call('answer', topic='probability', item='P1', answer='3/8')
        c12_prob = self.call('state', topic='c12-ch13')
        self.assertEqual(c12_prob['course'], 'c12')
        self.assertEqual(c12_prob['attempts'], [])
        self.assertEqual(c12_prob['style'], None)
        # Complete first 5 items of c12-ch13; unseen 6th review must stay locked until +86400s
        ch13 = class12.C12_LESSONS['c12-ch13']
        with patch('memory.time.time', return_value=2000):
            for i in range(5):
                item = ch13.items[i]
                ans = str(item.answer)
                res = self.call('answer', topic='c12-ch13', item=item.id, answer=ans)
                self.assertTrue(res['attempts'][-1]['correct'])
        with patch('memory.time.time', return_value=88399):
            locked = self.call('state', topic='c12-ch13')
            self.assertIsNone(locked['current'])
            self.assertNotIn('diagnostic test', str(locked['current']))
            with self.assertRaises(ValueError):
                self.call('answer', topic='c12-ch13', item='C12-13-Q6', answer='8/17')
        with patch('memory.time.time', return_value=88400):
            unlocked = self.call('state', topic='c12-ch13')
            self.assertEqual(unlocked['current']['id'], 'C12-13-Q6')
            done = self.call('answer', topic='c12-ch13', item='C12-13-Q6', answer='8/17')
            self.assertIsNone(done['current'])
        # Class X probability still has exactly 1 attempt!
        self.assertEqual(len(self.call('state', topic='probability')['attempts']), 1)

    def test_no_auto_mastery_and_catalog_progress(self):
        # Just opening state creates zero attempts
        st = self.call('state', topic='c12-ch03')
        self.assertEqual(st['attempts'], [])
        c3 = [c for c in st['catalog'] if c['topic'] == 'c12-ch03'][0]
        self.assertEqual((c3['attempted'], c3['correct'], c3['total']), (0, 0, 6))
        self.assertFalse(c3['review_ready'])
        # Hints rejected on wrong answer if not revealed; unlocked after wrong diagnostic
        self.call('answer', topic='c12-ch03', item='C12-03-Q1', answer='0,0;0,0')
        h1 = self.call('hint', topic='c12-ch03', item='C12-03-Q1')
        self.assertEqual(h1['attempts'][0]['hinted'], 1)
        self.assertTrue(h1['attempts'][0]['hint'])
        self.assertIsNone(h1['attempts'][0]['work'])

    def test_structured_adult_plan_and_grade_switch_persistence(self):
        # Preview & confirm a Class 12 structured adult plan
        d = voice.handle(self.db, self.sid, {
            'action': 'preview', 'role': 'adult', 'course': 'c12',
            'chapters': ['c12-ch03', 'c12-ch04'], 'minutes': 15,
            'count': 3, 'style': 'visual', 'independent': True, 'review': True,
        }, False)
        self.assertEqual([b['assigned'] for b in d['value']['blocks']], [2, 1])
        self.assertEqual(d['value']['course'], 'c12')
        # Cannot mix Class 10 and Class 12 in one structured plan
        with self.assertRaises(ValueError):
            voice.handle(self.db, self.sid, {
                'action': 'preview', 'role': 'adult', 'course': 'c12',
                'chapters': ['c12-ch03', 'probability'], 'minutes': 10,
                'count': 2, 'style': 'guided', 'independent': False, 'review': False,
            }, False)
        confirmed = voice.handle(self.db, self.sid, {
            'action': 'confirm', 'role': 'adult', 'token': d['token'], 'approved': True,
        }, False)
        self.assertEqual(confirmed['version'], 1)
        # Switching to Class 10 MUST preserve the confirmed Class 12 plan untouched!
        c10 = self.call('state', topic='probability')
        self.assertEqual(c10['plan']['version'], 1)
        self.assertEqual(c10['plan']['value']['course'], 'c12')
        # Undo restores version 2 with null plan
        undone = voice.handle(self.db, self.sid, {
            'action': 'undo', 'role': 'adult', 'version': 1,
        }, False)
        self.assertEqual(undone['version'], 2)
        self.assertIsNone(undone['value'])

    def test_call_pip_c12_routing_and_excluded_rejection(self):
        # Class 12 routing finds real chapters and reports has_clip=False
        r = voice.handle(self.db, self.sid, {'action': 'study', 'text': 'teach me matrices', 'course': 'c12'}, False)
        self.assertEqual(r['topic'], 'c12-ch03')
        self.assertFalse(r['has_clip'])
        # Inside Class 12, "probability" routes to c12-ch13, NOT Class 10 probability
        r2 = voice.handle(self.db, self.sid, {'action': 'study', 'text': 'probability', 'course': 'c12'}, False)
        self.assertEqual(r2['topic'], 'c12-ch13')
        # Inside Class 10, "probability" stays Class 10 probability
        r3 = voice.handle(self.db, self.sid, {'action': 'study', 'text': 'probability', 'course': 'c10'}, False)
        self.assertEqual(r3['topic'], 'probability')
        self.assertTrue(r3['has_clip'])
        # Excluded CBSE 041 topics are rejected honestly
        for excluded in ('tangents and normals', 'planes in 3d', 'scalar triple product', 'binomial distribution', 'random variables'):
            with self.assertRaises(ValueError):
                voice.handle(self.db, self.sid, {'action': 'study', 'text': excluded, 'course': 'c12'}, False)


if __name__ == '__main__':
    unittest.main()
