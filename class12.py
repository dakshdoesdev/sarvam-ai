"""Original CBSE/NCERT Class XII Mathematics (Code 041, 2026-27) catalog & items.

All explanations, examples, diagrams, and exercises are original.
No copied NCERT textbook exercises or images. Deterministic grading only:
exact rationals (fractions.Fraction), fixed choice IDs, structured tuples,
and 2x2 matrices. Zero eval(), zero symbolic parser, zero LLM grading.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import re

CBSE_SYLLABUS_URL = (
    'https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/'
    'Maths_SecP2_2026-27.pdf#page=7'
)
NCERT_PART1_URL = 'https://ncert.nic.in/textbook.php?lemh1=1-6'
NCERT_PART2_URL = 'https://ncert.nic.in/textbook.php?lemh2=7-7'

NUM_RE = re.compile(r'[+-]?(?:[0-9]{1,9}(?:/[0-9]{1,9}|\.[0-9]{1,9})?|\.[0-9]{1,9})')

UNITS = (
    {
        'id': 'u1',
        'num': 'I',
        'title': 'Relations and Functions',
        'marks': 8,
        'chapters': ('c12-ch01', 'c12-ch02'),
    },
    {
        'id': 'u2',
        'num': 'II',
        'title': 'Algebra',
        'marks': 10,
        'chapters': ('c12-ch03', 'c12-ch04'),
    },
    {
        'id': 'u3',
        'num': 'III',
        'title': 'Calculus',
        'marks': 35,
        'chapters': ('c12-ch05', 'c12-ch06', 'c12-ch07', 'c12-ch08', 'c12-ch09'),
    },
    {
        'id': 'u4',
        'num': 'IV',
        'title': 'Vectors and Three-Dimensional Geometry',
        'marks': 14,
        'chapters': ('c12-ch10', 'c12-ch11'),
    },
    {
        'id': 'u5',
        'num': 'V',
        'title': 'Linear Programming',
        'marks': 5,
        'chapters': ('c12-ch12',),
    },
    {
        'id': 'u6',
        'num': 'VI',
        'title': 'Probability',
        'marks': 8,
        'chapters': ('c12-ch13',),
    },
)

THEORY_MARKS = 80
INTERNAL_MARKS = 20

EXCLUDED_TOPICS = (
    'Tangents and normals (Ch 6)',
    'Approximations using differentials (Ch 6)',
    'Definite integral as the limit of a sum (Ch 7)',
    'Equations of planes, coplanar lines & line-plane angles (Ch 11)',
    'Scalar triple product of vectors (Ch 10)',
    'Mathematical formulation of LPP word problems (Ch 12)',
    'Random variables, mean/variance & binomial distribution (Ch 13)',
    'Elementary row/column matrix operations & determinant properties (Ch 3–4)',
    'Composite/inverse function proofs & Rolle’s / Lagrange’s MVT (Ch 1, 5)',
)

COURSE_12_META = {
    'id': 'c12',
    'title': 'Class 12 · Maths (041)',
    'short': 'Class 12',
    'code': '041',
    'session': '2026–27',
    'syllabus_url': CBSE_SYLLABUS_URL,
    'part1_url': NCERT_PART1_URL,
    'part2_url': NCERT_PART2_URL,
    'theory_marks': THEORY_MARKS,
    'internal_marks': INTERNAL_MARKS,
    'weight_note': 'Unit weightage only (80 theory + 20 internal). CBSE specifies no chapter-wise weightage.',
    'excluded': EXCLUDED_TOPICS,
    'units': UNITS,
}


def parse_fraction(raw):
    if not isinstance(raw, str):
        raise ValueError('Invalid number')
    cleaned = raw.strip()
    if len(cleaned) > 24 or not NUM_RE.fullmatch(cleaned):
        raise ValueError('Enter a fraction or decimal')
    try:
        return F(cleaned)
    except ZeroDivisionError:
        raise ValueError('Denominator cannot be zero') from None


def parse_tuple(raw, length):
    if not isinstance(raw, str):
        raise ValueError('Invalid tuple')
    cleaned = raw.strip()
    if len(cleaned) > 80:
        raise ValueError('Input too long')
    if (cleaned.startswith('(') and cleaned.endswith(')')) or (
            cleaned.startswith('[') and cleaned.endswith(']')):
        cleaned = cleaned[1:-1].strip()
    parts = [p.strip() for p in cleaned.split(',')]
    if len(parts) != length:
        raise ValueError(f'Enter {length} comma-separated numbers')
    return tuple(parse_fraction(p) for p in parts)


def parse_matrix2(raw):
    if not isinstance(raw, str):
        raise ValueError('Invalid matrix')
    cleaned = raw.strip()
    if len(cleaned) > 80:
        raise ValueError('Input too long')
    rows = [r.strip() for r in cleaned.split(';')]
    if len(rows) != 2:
        raise ValueError('Use format a,b;c,d')
    values = []
    for row in rows:
        cols = [c.strip() for c in row.split(',')]
        if len(cols) != 2:
            raise ValueError('Each row needs 2 numbers')
        values.extend(parse_fraction(c) for c in cols)
    return tuple(values)


@dataclass(frozen=True)
class ChoiceOption:
    id: str
    label: str


@dataclass(frozen=True)
class C12Item:
    id: str
    title: str
    phase: str  # diagnostic | practice | transfer | review
    kind: str   # fraction | choice | tuple | matrix2
    prompt: str
    hint1: str
    hint2: str
    hint_hi: str
    answer: object
    distractors: dict
    work: str
    options: tuple = ()
    tuple_labels: tuple = ()
    diagram: dict = None
    placeholder: str = ''
    formula: str = ''

    def grade(self, raw):
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError('Answer required')
        if self.kind == 'fraction':
            value = parse_fraction(raw)
            return value == self.answer, self.distractors.get(value)
        if self.kind == 'choice':
            cleaned = raw.strip()
            valid = {o.id for o in self.options}
            if cleaned not in valid:
                raise ValueError('Select one of the listed options')
            return cleaned == self.answer, self.distractors.get(cleaned)
        if self.kind == 'tuple':
            value = parse_tuple(raw, len(self.answer))
            return value == self.answer, self.distractors.get(value)
        if self.kind == 'matrix2':
            value = parse_matrix2(raw)
            return value == self.answer, self.distractors.get(value)
        raise ValueError('Unsupported grader')

    def public_choices(self):
        if self.kind == 'choice':
            return [{'id': o.id, 'label': o.label} for o in self.options]
        return []


@dataclass(frozen=True)
class C12Lesson:
    topic: str
    course: str
    unit_id: str
    unit_num: str
    unit_title: str
    unit_marks: int
    chapter_num: int
    short_title: str
    title: str
    part: str
    source: str
    syllabus_url: str
    status: str  # ready | partial
    summary: str
    explanation: tuple
    worked_example: dict
    objectives: tuple  # tuple of dicts {'label': str, 'status': 'covered'|'coming_next'}
    items: tuple
    voice_script: str
    review_index: int = 5
    excluded_note: str = ''


def _opt(oid, label):
    return ChoiceOption(oid, label)


def _obj(label, status='covered'):
    return {'label': label, 'status': status}


def _ch(topic, unit_id, unit_num, unit_title, unit_marks, num, short_title, title, part, ncert_code,
        summary, explanation, worked_example, objectives, items, voice_script, excluded_note='',
        status=None):
    if status is None:
        status = 'ready' if all(o['status'] == 'covered' for o in objectives) else 'partial'
    return C12Lesson(
        topic=topic,
        course='c12',
        unit_id=unit_id,
        unit_num=unit_num,
        unit_title=unit_title,
        unit_marks=unit_marks,
        chapter_num=num,
        short_title=short_title,
        title=title,
        part=part,
        source=f'https://ncert.nic.in/textbook.php?{ncert_code}',
        syllabus_url=CBSE_SYLLABUS_URL,
        status=status,
        summary=summary,
        explanation=explanation,
        worked_example=worked_example,
        objectives=objectives,
        items=items,
        voice_script=voice_script,
        review_index=len(items) - 1,
        excluded_note=excluded_note,
    )


C12_CHAPTERS = (
    # ── Chapter 1: Relations and Functions ───────────────────────────
    _ch(
        'c12-ch01', 'u1', 'I', 'Relations and Functions', 8, 1,
        'Relations & Functions', 'Ch 1 · Relations and Functions', 'Part I', 'lemh1=1-6',
        'Reflexive, symmetric, transitive, equivalence relations; one-one and onto functions.',
        (
            'A relation R on set A is reflexive if (a, a) ∈ R for every a ∈ A, symmetric if (a, b) ∈ R implies (b, a) ∈ R, and transitive if (a, b) and (b, c) in R imply (a, c) ∈ R.',
            'A relation satisfying all three properties is an equivalence relation and splits A into disjoint equivalence classes.',
            'A function f: A → B is one-one (injective) if f(x₁) = f(x₂) ⇒ x₁ = x₂, and onto (surjective) if every b ∈ B has at least one preimage in A.',
        ),
        {
            'title': 'Worked example · Testing an equivalence relation',
            'problem': 'On A = {1, 2, 3}, is R = {(1,1), (2,2), (3,3), (1,2), (2,1)} an equivalence relation?',
            'steps': (
                'Reflexive: (1,1), (2,2), (3,3) are all present. ✓',
                'Symmetric: (1,2) has its reverse (2,1). ✓',
                'Transitive: (1,2) and (2,1) give (1,1), which is in R. ✓',
                'Conclusion: R is an equivalence relation with classes {1, 2} and {3}.',
            ),
        },
        (
            _obj('Reflexive, symmetric, transitive classification', 'covered'),
            _obj('Equivalence relations & partitions', 'covered'),
            _obj('One-one (injective) and onto (surjective) checks', 'covered'),
            _obj('Counting equivalence relations & onto functions', 'covered'),
            _obj('Written proof problems on general sets', 'coming_next'),
        ),
        (
            C12Item(
                'C12-01-Q1', 'Relation properties', 'diagnostic', 'choice',
                'On A = {1, 2, 3}, consider R = {(1,1), (2,2), (3,3), (1,2), (2,1), (2,3)}. Which property holds?',
                'Check all diagonal pairs (a,a) first, then reverse pairs (b,a), then chains (a,b)+(b,c).',
                '(3,2) is missing and (1,3) is missing. Which single property still holds for all a ∈ A?',
                'Pehle diagonal (1,1),(2,2),(3,3) dekho. Phir ulta pair aur chain check karo.',
                'reflexive_only',
                {
                    'symmetric_only': 'Check (2,3): is (3,2) in R?',
                    'transitive_only': 'Check (1,2) and (2,3): is (1,3) in R?',
                    'equivalence': 'An equivalence relation needs symmetric and transitive too.',
                },
                'All diagonal pairs (1,1), (2,2), (3,3) are in R so it is reflexive. (2,3) ∈ R but (3,2) ∉ R so it is not symmetric. (1,2) and (2,3) are in R but (1,3) ∉ R so it is not transitive.',
                options=(
                    _opt('reflexive_only', 'Reflexive only'),
                    _opt('symmetric_only', 'Symmetric only'),
                    _opt('transitive_only', 'Transitive only'),
                    _opt('equivalence', 'Equivalence relation'),
                ),
                diagram={'type': 'relation', 'nodes': ['1', '2', '3'], 'edges': [[0, 0], [1, 1], [2, 2], [0, 1], [1, 0], [1, 2]]},
            ),
            C12Item(
                'C12-01-Q2', 'Equivalence test', 'diagnostic', 'choice',
                'Let R on the integers ℤ be defined by (a, b) ∈ R iff a − b is divisible by 3. How is R classified?',
                'Test a − a, then b − a, then (a − b) + (b − c).',
                '3 divides 0, divides −(a − b), and divides the sum of two multiples of 3.',
                'a − a = 0 hamesha 3 se divide hota hai. Ulta aur sum bhi check karo.',
                'equivalence',
                {
                    'reflexive_only': 'If 3 divides a − b, it also divides b − a and sums of multiples.',
                    'not_reflexive': 'a − a = 0 = 3 × 0, which is divisible by 3.',
                    'not_transitive': 'Adding two multiples of 3 always yields a multiple of 3.',
                },
                'Reflexive since 3 | (a − a) = 0. Symmetric since 3 | (a − b) implies 3 | (b − a). Transitive since 3 | (a − b) and 3 | (b − c) imply 3 | (a − c). Hence R is an equivalence relation.',
                options=(
                    _opt('equivalence', 'Equivalence relation'),
                    _opt('reflexive_only', 'Reflexive only'),
                    _opt('not_reflexive', 'Not reflexive'),
                    _opt('not_transitive', 'Symmetric but not transitive'),
                ),
            ),
            C12Item(
                'C12-01-Q3', 'One-one & onto', 'diagnostic', 'choice',
                'Classify the function f: ℝ → ℝ defined by f(x) = x² + 1.',
                'Can two different inputs give the same output? Can f(x) ever equal 0?',
                'Compare f(−2) and f(2), and note x² ≥ 0 so x² + 1 ≥ 1.',
                'Check karo kya do alag x same output dete hain, aur kya 0 kabhi milta hai.',
                'neither',
                {
                    'one_one_not_onto': 'Check f(−2) and f(2): both give 5.',
                    'onto_not_one_one': 'Since x² ≥ 0, outputs below 1 have no real preimage.',
                    'bijective': 'It fails both injectivity and surjectivity on ℝ.',
                },
                'f(−2) = f(2) = 5 with −2 ≠ 2, so f is not one-one. The range is [1, ∞) ≠ ℝ, so 0 has no preimage and f is not onto.',
                options=(
                    _opt('neither', 'Neither one-one nor onto'),
                    _opt('one_one_not_onto', 'One-one, not onto'),
                    _opt('onto_not_one_one', 'Onto, not one-one'),
                    _opt('bijective', 'Both one-one and onto'),
                ),
            ),
            C12Item(
                'C12-01-Q4', 'Counting partitions', 'practice', 'fraction',
                'How many distinct equivalence relations exist on the 3-element set {1, 2, 3}?',
                'Each equivalence relation corresponds to a unique partition of {1, 2, 3}.',
                'Count partitions of sizes: (3), (2+1), and (1+1+1).',
                'Equivalence relations = set ko groups mein baantne ke total tarike.',
                F(5),
                {
                    F(3): 'Count all three ways to split 2 elements into one pair plus a singleton.',
                    F(4): 'Include the identity relation ({1},{2},{3}) and the universal relation ({1,2,3}).',
                    F(6): 'Order of groups does not matter in a partition.',
                },
                'Equivalence relations match partitions of {1, 2, 3}: 1 of shape {1,2,3}, 3 of shape {pair}+{single} (namely {1,2}|{3}, {1,3}|{2}, {2,3}|{1}), and 1 of shape {1}|{2}|{3}. Total = 1 + 3 + 1 = 5.',
                placeholder='Whole number',
            ),
            C12Item(
                'C12-01-Q5', 'Changed context · ℤ → ℤ', 'transfer', 'choice',
                'Classify the function g: ℤ → ℤ given by g(n) = 2n + 1.',
                'Solve g(n₁) = g(n₂) and check whether every integer can be written as 2n + 1.',
                'Every output is odd. Can an even integer like 4 be reached for integer n?',
                '2n + 1 hamesha odd number deta hai. Even numbers ka kya?',
                'one_one_not_onto',
                {
                    'bijective': 'Can 2n + 1 equal 4 for an integer n?',
                    'onto_not_one_one': '2n₁ + 1 = 2n₂ + 1 simplifies to n₁ = n₂.',
                    'neither': 'Linear maps with non-zero slope are injective.',
                },
                'If 2n₁ + 1 = 2n₂ + 1, then n₁ = n₂, so g is one-one. Outputs are always odd, so even integers (e.g., 4) have no integer preimage, meaning g is not onto.',
                options=(
                    _opt('one_one_not_onto', 'One-one, not onto'),
                    _opt('onto_not_one_one', 'Onto, not one-one'),
                    _opt('bijective', 'Both one-one and onto'),
                    _opt('neither', 'Neither one-one nor onto'),
                ),
            ),
            C12Item(
                'C12-01-Q6', 'Later recall · Onto count', 'review', 'fraction',
                'How many onto (surjective) functions exist from a 4-element set A to a 2-element set B?',
                'Start with all functions from A to B and remove the constant ones.',
                'Total functions = 2⁴. Subtract functions that hit only one element of B.',
                'Total functions mein se constant functions hata do.',
                F(14),
                {
                    F(16): 'Remember to exclude the 2 constant functions that miss an element of B.',
                    F(8): 'Each of the 4 inputs has 2 choices, so total is 2⁴, not 4 × 2.',
                },
                'There are 2⁴ = 16 functions from A to B. Exactly 2 map every element to the same output (not onto). Remaining onto functions = 16 − 2 = 14.',
                placeholder='Whole number',
            ),
        ),
        'Relations and functions cover reflexive, symmetric, transitive, and equivalence relations, plus one-one and onto functions.',
        excluded_note='Composition of functions and invertibility proofs are excluded from the current CBSE 041 board syllabus.',
    ),

    # ── Chapter 2: Inverse Trigonometric Functions ───────────────────
    _ch(
        'c12-ch02', 'u1', 'I', 'Relations and Functions', 8, 2,
        'Inverse Trig', 'Ch 2 · Inverse Trigonometric Functions', 'Part I', 'lemh1=2-6',
        'Domain, range, principal value branches, and graphs of inverse trig functions.',
        (
            'sin⁻¹ x has domain [−1, 1] and principal value branch [−π/2, π/2].',
            'cos⁻¹ x has domain [−1, 1] and principal value branch [0, π].',
            'tan⁻¹ x has domain ℝ and principal branch (−π/2, π/2); cot⁻¹ x has domain ℝ and principal branch (0, π).',
        ),
        {
            'title': 'Worked example · Principal value inside the branch',
            'problem': 'Find the principal value of sin⁻¹(−√3/2).',
            'steps': (
                'We need θ ∈ [−π/2, π/2] such that sin θ = −√3/2.',
                'Since sin(π/3) = √3/2 and sin(−θ) = −sin θ, θ = −π/3.',
                'Check: −π/3 lies in [−π/2, π/2]. Answer: −π/3.',
            ),
        },
        (
            _obj('Principal value of sin⁻¹, cos⁻¹, tan⁻¹, cot⁻¹', 'covered'),
            _obj('Composition sin⁻¹(sin θ) inside principal branch', 'covered'),
            _obj('Domain of shifted inverse trig expressions', 'covered'),
            _obj('Reading & sketching inverse trig graphs', 'coming_next'),
        ),
        (
            C12Item(
                'C12-02-Q1', 'Principal value of sin⁻¹', 'diagnostic', 'choice',
                'Find the principal value of sin⁻¹(−1/2).',
                'Remember the principal branch of sin⁻¹ is [−π/2, π/2].',
                'Which angle in [−π/2, π/2] has sine equal to −1/2?',
                'sin⁻¹ ka range [−π/2, π/2] hota hai. Isme −1/2 kiska sine hai?',
                'neg_pi_6',
                {
                    '7pi_6': '7π/6 is outside the principal branch [−π/2, π/2].',
                    'pi_6': 'sin(π/6) = +1/2, not −1/2.',
                    '5pi_6': 'sin(5π/6) = +1/2 and 5π/6 > π/2.',
                },
                'The principal value branch of sin⁻¹ is [−π/2, π/2]. Since sin(−π/6) = −1/2 and −π/6 ∈ [−π/2, π/2], the principal value is −π/6.',
                options=(
                    _opt('neg_pi_6', '−π/6'),
                    _opt('pi_6', 'π/6'),
                    _opt('5pi_6', '5π/6'),
                    _opt('7pi_6', '7π/6'),
                ),
                diagram={'type': 'invtrig', 'fn': 'asin'},
            ),
            C12Item(
                'C12-02-Q2', 'Principal value of cos⁻¹', 'diagnostic', 'choice',
                'Find the principal value of cos⁻¹(−√3/2).',
                'The principal branch of cos⁻¹ is [0, π], not [−π/2, π/2].',
                'Cosine is negative in quadrant II: compute π − π/6.',
                'cos⁻¹ ka range [0, π] hai. π mein se π/6 ghatayein.',
                '5pi_6',
                {
                    'neg_pi_6': 'cos(−π/6) = +√3/2, and −π/6 is outside [0, π].',
                    'pi_6': 'cos(π/6) = +√3/2.',
                    '2pi_3': 'cos(2π/3) = −1/2, not −√3/2.',
                },
                'For cos⁻¹ x, θ ∈ [0, π]. Since cos(π/6) = √3/2, cos(π − π/6) = cos(5π/6) = −√3/2. Since 5π/6 ∈ [0, π], the principal value is 5π/6.',
                options=(
                    _opt('5pi_6', '5π/6'),
                    _opt('neg_pi_6', '−π/6'),
                    _opt('pi_6', 'π/6'),
                    _opt('2pi_3', '2π/3'),
                ),
            ),
            C12Item(
                'C12-02-Q3', 'Principal value of tan⁻¹', 'diagnostic', 'choice',
                'Find the principal value of tan⁻¹(−√3).',
                'The principal branch of tan⁻¹ is the open interval (−π/2, π/2).',
                'tan(π/3) = √3, so negate the angle.',
                'tan⁻¹ ka range (−π/2, π/2) hai. Negative sign andar le jao.',
                'neg_pi_3',
                {
                    '2pi_3': '2π/3 lies outside (−π/2, π/2).',
                    'neg_pi_6': 'tan(−π/6) = −1/√3, not −√3.',
                    'pi_3': 'tan(π/3) = +√3.',
                },
                'Since tan(−π/3) = −tan(π/3) = −√3 and −π/3 ∈ (−π/2, π/2), the principal value is −π/3.',
                options=(
                    _opt('neg_pi_3', '−π/3'),
                    _opt('neg_pi_6', '−π/6'),
                    _opt('2pi_3', '2π/3'),
                    _opt('pi_3', 'π/3'),
                ),
            ),
            C12Item(
                'C12-02-Q4', 'cot⁻¹ branch', 'practice', 'choice',
                'Find the principal value of cot⁻¹(−1).',
                'The principal branch of cot⁻¹ is (0, π).',
                'Look in quadrant II where cot(π − θ) = −cot θ.',
                'cot⁻¹ ka principal range (0, π) hota hai.',
                '3pi_4',
                {
                    'neg_pi_4': '−π/4 is outside (0, π); use π − π/4 instead.',
                    'pi_4': 'cot(π/4) = +1.',
                    '5pi_4': '5π/4 is greater than π.',
                },
                'cot⁻¹ takes values in (0, π). Since cot(3π/4) = cot(π − π/4) = −cot(π/4) = −1, the principal value is 3π/4.',
                options=(
                    _opt('3pi_4', '3π/4'),
                    _opt('neg_pi_4', '−π/4'),
                    _opt('pi_4', 'π/4'),
                    _opt('5pi_4', '5π/4'),
                ),
            ),
            C12Item(
                'C12-02-Q5', 'Changed context · Composition', 'transfer', 'choice',
                'Evaluate sin⁻¹(sin(2π/3)).',
                'Do not cancel sin⁻¹ and sin blindly — check if 2π/3 ∈ [−π/2, π/2].',
                'Rewrite sin(2π/3) as sin(π − 2π/3) = sin(π/3).',
                '2π/3 range ke bahar hai, isliye sin(π − θ) use karo.',
                'pi_3',
                {
                    '2pi_3': '2π/3 > π/2, so it is outside the principal branch of sin⁻¹.',
                    'neg_pi_3': 'sin(2π/3) is positive (+√3/2).',
                    'pi_6': 'sin(π/6) = 1/2, not √3/2.',
                },
                'Since 2π/3 ∉ [−π/2, π/2], rewrite sin(2π/3) = sin(π − 2π/3) = sin(π/3). Because π/3 ∈ [−π/2, π/2], sin⁻¹(sin(2π/3)) = π/3.',
                options=(
                    _opt('pi_3', 'π/3'),
                    _opt('2pi_3', '2π/3'),
                    _opt('neg_pi_3', '−π/3'),
                    _opt('pi_6', 'π/6'),
                ),
            ),
            C12Item(
                'C12-02-Q6', 'Later recall · Domain', 'review', 'choice',
                'Find the domain of f(x) = cos⁻¹(2x − 1).',
                'The argument inside cos⁻¹ must lie in [−1, 1].',
                'Solve −1 ≤ 2x − 1 ≤ 1 for x.',
                '−1 ≤ 2x − 1 ≤ 1 solve karke x ki range nikalo.',
                '0_to_1',
                {
                    'neg1_to_1': 'That is the range of 2x − 1, not x.',
                    '0_to_2': 'After adding 1 to get 0 ≤ 2x ≤ 2, divide by 2.',
                    'neg1_to_0': 'Adding 1 to −1 gives 0, not −2.',
                },
                'We require −1 ≤ 2x − 1 ≤ 1. Adding 1 gives 0 ≤ 2x ≤ 2. Dividing by 2 gives 0 ≤ x ≤ 1, so the domain is [0, 1].',
                options=(
                    _opt('0_to_1', '[0, 1]'),
                    _opt('neg1_to_1', '[−1, 1]'),
                    _opt('0_to_2', '[0, 2]'),
                    _opt('neg1_to_0', '[−1, 0]'),
                ),
            ),
        ),
        'Inverse trigonometric functions focus on domain, range, principal value branches, and graphs.',
        excluded_note='Elementary properties of inverse trig functions are excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 3: Matrices ──────────────────────────────────────────
    _ch(
        'c12-ch03', 'u2', 'II', 'Algebra', 10, 3,
        'Matrices', 'Ch 3 · Matrices', 'Part I', 'lemh1=3-6',
        'Order, types, operations, transpose, symmetric/skew-symmetric, 2×2 multiplication & inverses.',
        (
            'Matrix addition and scalar multiplication act entry-by-entry on matrices of the same order.',
            'Product AB is defined only when columns of A equal rows of B; in general AB ≠ BA, and non-zero matrices can satisfy AB = 0.',
            'A matrix is symmetric if Aᵀ = A and skew-symmetric if Aᵀ = −A (all diagonal entries of a skew-symmetric matrix are 0).',
        ),
        {
            'title': 'Worked example · 2×2 matrix inverse',
            'problem': 'Find the inverse of A = [[2, 1], [5, 3]].',
            'steps': (
                'Determinant: |A| = 2(3) − 1(5) = 6 − 5 = 1 ≠ 0, so A⁻¹ exists.',
                'Swap main diagonal and negate off-diagonal: adj(A) = [[3, −1], [−5, 2]].',
                'Divide by |A| = 1: A⁻¹ = [[3, −1], [−5, 2]]. Check: A · A⁻¹ = I.',
            ),
        },
        (
            _obj('Scalar multiplication & addition/subtraction', 'covered'),
            _obj('2×2 matrix multiplication & order rules', 'covered'),
            _obj('Non-commutativity & non-zero zero product', 'covered'),
            _obj('Symmetric / skew-symmetric matrix properties', 'covered'),
            _obj('Inverse of an invertible 2×2 matrix', 'covered'),
            _obj('Proof of uniqueness of inverse', 'coming_next'),
        ),
        (
            C12Item(
                'C12-03-Q1', 'Linear combination 2A − B', 'diagnostic', 'matrix2',
                'Compute 2A − B for the two 2×2 matrices shown below.',
                'Double every entry of A first, then subtract the matching entry of B.',
                'Top row: (2·2 − 1, 2·(−1) − 5). Bottom row: (2·3 − (−2), 2·4 − 0).',
                'Pehle A ke har number ko 2 se multiply karo, phir B ghatao.',
                (F(3), F(-7), F(8), F(8)),
                {},
                '2A = [[4, −2], [6, 8]]. Subtracting B = [[1, 5], [−2, 0]] gives [[4−1, −2−5], [6−(−2), 8−0]] = [[3, −7], [8, 8]].',
                diagram={'type': 'matrix_pair', 'op': '2A − B', 'a': [[2, -1], [3, 4]], 'b': [[1, 5], [-2, 0]]},
            ),
            C12Item(
                'C12-03-Q2', '2×2 multiplication', 'diagnostic', 'matrix2',
                'Compute the matrix product AB for the matrices shown.',
                'Multiply row i of A by column j of B and sum the products.',
                'Top-left = 1·2 + 2·1 = 4. Top-right = 1·(−1) + 2·4 = 7.',
                'A ki row aur B ke column ko pairwise multiply karke add karo.',
                (F(4), F(7), F(6), F(-3)),
                {},
                'Row 1 · Col 1 = 1(2)+2(1) = 4; Row 1 · Col 2 = 1(−1)+2(4) = 7; Row 2 · Col 1 = 3(2)+0(1) = 6; Row 2 · Col 2 = 3(−1)+0(4) = −3.',
                diagram={'type': 'matrix_pair', 'op': 'A × B', 'a': [[1, 2], [3, 0]], 'b': [[2, -1], [1, 4]]},
            ),
            C12Item(
                'C12-03-Q3', 'Zero product phenomenon', 'diagnostic', 'choice',
                'For non-zero matrices A = [[0, 1], [0, 0]] and B = [[1, 0], [0, 0]], what is AB?',
                'Compute each row-by-column dot product carefully.',
                'Row 1 of A is (0, 1) and Col 1 of B is (1, 0): dot product is 0·1 + 1·0.',
                'Row 1 × Col 1 = 0·1 + 1·0 = 0. Saari entries check karo.',
                'zero_matrix',
                {
                    'identity': 'Neither A nor B is invertible here, so AB cannot be I.',
                    'equal_ba': 'Check BA = [[0, 1], [0, 0]] ≠ AB!',
                    'equals_a': 'The 1 in A multiplies the 0 entries in row 2 of B.',
                },
                'AB = [[0·1+1·0, 0·0+1·0], [0·1+0·0, 0·0+0·0]] = [[0, 0], [0, 0]]. Meanwhile BA = [[0, 1], [0, 0]], showing both AB = 0 for non-zero matrices and AB ≠ BA.',
                options=(
                    _opt('zero_matrix', 'Zero matrix [[0, 0], [0, 0]]'),
                    _opt('identity', 'Identity matrix [[1, 0], [0, 1]]'),
                    _opt('equal_ba', 'Same as BA'),
                    _opt('equals_a', 'Equal to A'),
                ),
            ),
            C12Item(
                'C12-03-Q4', 'Skew-symmetric entry', 'practice', 'fraction',
                'If M = [[0, 3, −5], [−3, 0, k], [5, −2, 0]] is skew-symmetric, find k.',
                'For a skew-symmetric matrix, Mᵀ = −M, so mᵢⱼ = −mⱼᵢ.',
                'Compare entry m₂₃ = k with m₃₂ = −2.',
                'Skew-symmetric mein opposite entries ke signs ulte hote hain.',
                F(2),
                {
                    F(-2): 'That would make M symmetric in those two spots, not skew-symmetric.',
                    F(0): 'Only diagonal entries are forced to be zero.',
                },
                'Since M is skew-symmetric, m₂₃ = −m₃₂. Given m₃₂ = −2, we get k = −(−2) = 2.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-03-Q5', 'Changed context · Order', 'transfer', 'fraction',
                'Matrix A has order 2 × 3 and matrix B has order 3 × 4. How many entries are in the product AB?',
                'When multiplying (m × n) by (n × p), the inner dimensions match and the result is (m × p).',
                'AB has order 2 × 4. Multiply rows by columns.',
                'AB ka order 2 × 4 hoga. Total entries nikalo.',
                F(8),
                {
                    F(12): '3 × 4 is the size of B, not AB.',
                    F(6): '2 × 3 is the size of A, not AB.',
                },
                'A is 2×3 and B is 3×4, so AB is defined and has order 2×4. Total entries = 2 × 4 = 8.',
                placeholder='Whole number',
            ),
            C12Item(
                'C12-03-Q6', 'Later recall · Inverse', 'review', 'matrix2',
                'Find A⁻¹ for A = [[3, 1], [5, 2]].',
                'Compute det(A) = ad − bc first, then form (1/det)·[[d, −b], [−c, a]].',
                'det(A) = 3(2) − 1(5) = 1. Swap 3 and 2; negate 1 and 5.',
                'Diagonal swap karo, off-diagonal ka sign badlo, det se divide karo.',
                (F(2), F(-1), F(-5), F(3)),
                {},
                'det(A) = 6 − 5 = 1. Therefore A⁻¹ = (1/1)[[2, −1], [−5, 3]] = [[2, −1], [−5, 3]]. Verify: [[3,1],[5,2]]·[[2,−1],[−5,3]] = [[1,0],[0,1]].',
                diagram={'type': 'matrix_single', 'label': 'A =', 'a': [[3, 1], [5, 2]]},
            ),
        ),
        'Matrices covers order, types, addition, scalar and matrix multiplication, transpose, symmetry, and invertible 2×2 matrices.',
        excluded_note='Elementary row and column operations are excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 4: Determinants ──────────────────────────────────────
    _ch(
        'c12-ch04', 'u2', 'II', 'Algebra', 10, 4,
        'Determinants', 'Ch 4 · Determinants', 'Part I', 'lemh1=4-6',
        'Determinants up to 3×3, minors, cofactors, triangle area, adjoint/inverse & linear systems.',
        (
            'For [[a, b], [c, d]], det = ad − bc. For 3×3 matrices, expand along any row or column using cofactors Aᵢⱼ = (−1)^(i+j) Mᵢⱼ.',
            'Triangle area with vertices (x₁,y₁), (x₂,y₂), (x₃,y₃) is ½ |det([xᵢ, yᵢ, 1])|. Area = 0 tests collinearity.',
            'For an invertible square matrix A, A⁻¹ = adj(A)/|A|, and the unique solution to AX = B is X = A⁻¹B.',
        ),
        {
            'title': 'Worked example · Cofactor sign pattern',
            'problem': 'Find cofactor A₂₁ of B = [[5, 2], [−3, 4]].',
            'steps': (
                'Minor M₂₁ deletes row 2 and column 1, leaving 2.',
                'Sign factor is (−1)^(2+1) = (−1)³ = −1.',
                'Cofactor A₂₁ = (−1)(2) = −2.',
            ),
        },
        (
            _obj('2×2 & 3×3 determinant evaluation', 'covered'),
            _obj('Minors & cofactors with (−1)^(i+j) sign', 'covered'),
            _obj('Triangle area & collinearity check', 'covered'),
            _obj('Adjoint property |adj A| = |A|^(n−1)', 'covered'),
            _obj('2-variable unique linear system by matrix inverse', 'covered'),
            _obj('3-variable unique system full walkthroughs', 'coming_next'),
        ),
        (
            C12Item(
                'C12-04-Q1', '2×2 determinant', 'diagnostic', 'fraction',
                'Evaluate the determinant |[[4, −3], [2, 5]]|.',
                'Use ad − bc, paying close attention to the negative entry −3.',
                '4 × 5 = 20 and (−3) × 2 = −6. Subtract: 20 − (−6).',
                'ad − bc lagao. Double minus ka dhyan rakho.',
                F(26),
                {
                    F(14): 'Check the sign: subtracting (−6) adds 6.',
                    F(-26): 'Reverse order bc − ad flips the sign.',
                },
                'det = (4)(5) − (−3)(2) = 20 − (−6) = 26.',
                placeholder='Exact number',
                diagram={'type': 'matrix_single', 'label': 'det', 'a': [[4, -3], [2, 5]], 'bars': True},
            ),
            C12Item(
                'C12-04-Q2', 'Area of triangle', 'diagnostic', 'fraction',
                'Find the area (in sq units) of the triangle with vertices (1, 1), (5, 1), and (2, 7).',
                'Use ½ |det([xᵢ, yᵢ, 1])|.',
                'The base lies along y = 1 from x = 1 to x = 5 (length 4), height is 7 − 1 = 6.',
                'Determinant area formula ½|det| lagao ya base × height / 2 check karo.',
                F(12),
                {
                    F(24): 'Remember to multiply the absolute determinant by ½.',
                    F(6): 'Check the determinant: 1(1−7) − 1(5−2) + 1(35−2) = 24.',
                },
                'Area = ½ |det([[1,1,1],[5,1,1],[2,7,1]])| = ½ |1(1−7) − 1(5−2) + 1(35−2)| = ½ |−6 − 3 + 33| = ½(24) = 12 sq units.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-04-Q3', 'Cofactor A₁₂', 'diagnostic', 'fraction',
                'For A = [[1, 2, 0], [3, −1, 4], [2, 0, 5]], find the cofactor A₁₂.',
                'Delete row 1 and column 2 to find minor M₁₂, then apply (−1)^(1+2).',
                'M₁₂ = det([[3, 4], [2, 5]]) = 15 − 8 = 7. Multiply by −1.',
                'Row 1 aur column 2 hatao. Minor nikal kar −1 se multiply karo.',
                F(-7),
                {
                    F(7): '7 is the minor M₁₂. Cofactor A₁₂ includes the sign (−1)^(1+2) = −1.',
                    F(23): 'Use 3(5) − 4(2), not addition.',
                },
                'M₁₂ = det([[3, 4], [2, 5]]) = 15 − 8 = 7. A₁₂ = (−1)^(1+2) · 7 = −7.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-04-Q4', 'Linear system via inverse', 'practice', 'tuple',
                'Solve 2x + y = 5 and x − y = 1 using matrix inverse X = A⁻¹B. Enter (x, y).',
                'Write A = [[2, 1], [1, −1]] and B = [[5], [1]]. Compute det(A) = −3.',
                'A⁻¹ = (−1/3)[[−1, −1], [−1, 2]]. Multiply by [[5], [1]].',
                'A⁻¹B nikalo, phir original equations mein check karo.',
                (F(2), F(1)),
                {
                    (F(1), F(2)): 'Check 2(1) + 2 = 4 ≠ 5.',
                },
                'det(A) = −2 − 1 = −3. A⁻¹B = (−1/3)[[−6], [−3]] = [[2], [1]]. Verify: 2(2)+1 = 5 and 2−1 = 1.',
                tuple_labels=('x', 'y'),
            ),
            C12Item(
                'C12-04-Q5', 'Changed context · Collinear points', 'transfer', 'fraction',
                'Find k so that the three points (0, 2), (2, 6), and (4, k) are collinear.',
                'Three points are collinear when the determinant area equals 0.',
                'The line through (0, 2) and (2, 6) has slope 2. Step +2 right from (2, 6).',
                'Area = 0 rakho ya slope equal karo.',
                F(10),
                {
                    F(8): 'Check slope: (6−2)/(2−0) = 2, so (k−6)/(4−2) must also be 2.',
                    F(12): 'Check: 2(4) + 2 = 10.',
                },
                'Setting det([[0,2,1],[2,6,1],[4,k,1]]) = 0 gives −2(2−4) + 1(2k−24) = 0 ⇒ 4 + 2k − 24 = 0 ⇒ 2k = 20 ⇒ k = 10.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-04-Q6', 'Later recall · Adjoint determinant', 'review', 'fraction',
                'If A is a square matrix of order 3 with |A| = 4, find |adj A|.',
                'Use the identity |adj A| = |A|^(n − 1) where n is the matrix order.',
                'Here n = 3, so raise |A| = 4 to the power 3 − 1 = 2.',
                'Formula: |adj A| = |A|^(n−1). Yahan n = 3 hai.',
                F(16),
                {
                    F(64): '4³ = 64 uses exponent n instead of n − 1.',
                    F(4): 'That only holds for 2×2 matrices (n = 2).',
                    F(12): 'It is a power of |A|, not 3 × |A|.',
                },
                'For an n×n matrix, A·adj(A) = |A|I, so |A|·|adj A| = |A|ⁿ ⇒ |adj A| = |A|^(n−1) = 4² = 16.',
                placeholder='Whole number',
            ),
        ),
        'Determinants covers up to 3×3 determinants, minors, cofactors, triangle area, adjoint, inverse, and unique linear systems.',
        excluded_note='Properties of determinants (row/column operations) are excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 5: Continuity and Differentiability ──────────────────
    _ch(
        'c12-ch05', 'u3', 'III', 'Calculus', 35, 5,
        'Continuity & Diff.', 'Ch 5 · Continuity and Differentiability', 'Part I', 'lemh1=5-6',
        'Continuity, chain rule, inverse trig, implicit, exp/log, logarithmic & parametric derivatives.',
        (
            'A function f is continuous at x = c if left-hand limit, right-hand limit, and f(c) all exist and are equal.',
            'Chain rule: d/dx[f(g(x))] = f′(g(x))·g′(x). Useful inverse trig derivatives include (tan⁻¹ x)′ = 1/(1 + x²) and (sin⁻¹ x)′ = 1/√(1 − x²).',
            'For parametric curves x = x(t), y = y(t): dy/dx = (dy/dt)/(dx/dt), and d²y/dx² = [d/dt(dy/dx)] / (dx/dt).',
        ),
        {
            'title': 'Worked example · Parametric second derivative',
            'problem': 'If x = 2t and y = t², find d²y/dx².',
            'steps': (
                'dx/dt = 2, dy/dt = 2t ⇒ dy/dx = (2t)/2 = t.',
                'Differentiate dy/dx with respect to t, then divide by dx/dt: d²y/dx² = (1)/(2) = 1/2.',
                'Common trap: forgetting to divide by dx/dt on the second derivative!',
            ),
        },
        (
            _obj('Piecewise continuity condition', 'covered'),
            _obj('Chain rule & inverse trig derivatives', 'covered'),
            _obj('Implicit differentiation at a point', 'covered'),
            _obj('Exponential & logarithmic derivatives', 'covered'),
            _obj('Parametric second-order derivative', 'covered'),
            _obj('Logarithmic differentiation x^f(x) drills', 'coming_next'),
        ),
        (
            C12Item(
                'C12-05-Q1', 'Continuity at x = 2', 'diagnostic', 'fraction',
                'Find k so that f(x) = kx + 1 (for x ≤ 2) and f(x) = x² + 3 (for x > 2) is continuous at x = 2.',
                'Set the left-hand value f(2) equal to the right-hand limit as x → 2⁺.',
                '2k + 1 = 2² + 3 = 7. Solve for k.',
                'x = 2 par dono formulas ko barabar rakho.',
                F(3),
                {
                    F(4): 'Remember to subtract 1 before dividing by 2.',
                    F(7): '7 is the value of the limit, not k.',
                },
                'LHL = f(2) = 2k + 1. RHL = 2² + 3 = 7. Continuity requires 2k + 1 = 7 ⇒ 2k = 6 ⇒ k = 3.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-05-Q2', 'Chain rule evaluation', 'diagnostic', 'fraction',
                'For y = (2x + 1)³, find dy/dx at x = 1.',
                'Differentiate the outer cube first, then multiply by the derivative of (2x + 1).',
                'dy/dx = 3(2x + 1)² · 2. Plug in x = 1.',
                'Outer power rule × inner derivative 2.',
                F(54),
                {
                    F(27): 'Remember the inner derivative d/dx(2x + 1) = 2.',
                    F(18): 'Check (2(1) + 1)² = 3² = 9, not 3.',
                },
                'dy/dx = 3(2x + 1)² · 2 = 6(2x + 1)². At x = 1: 6(3)² = 6 × 9 = 54.',
                placeholder='Whole number',
            ),
            C12Item(
                'C12-05-Q3', 'Inverse trig derivative', 'diagnostic', 'choice',
                'Find d/dx [tan⁻¹(3x)].',
                'Use d/dx[tan⁻¹ u] = (1/(1 + u²)) · du/dx with u = 3x.',
                'Square the entire inner term: (3x)² = 9x², and multiply numerator by 3.',
                'u = 3x hai. u² = 9x² aur du/dx = 3.',
                '3_over_1p9x2',
                {
                    '1_over_1p9x2': 'Apply the chain rule: multiply by d/dx(3x) = 3.',
                    '3_over_1p3x2': 'Square the coefficient 3 as well: (3x)² = 9x².',
                    '3_over_sqrt': 'That square-root form is for sin⁻¹ u, not tan⁻¹ u.',
                },
                'With u = 3x, d/dx[tan⁻¹(3x)] = (1 / (1 + (3x)²)) · 3 = 3 / (1 + 9x²).',
                options=(
                    _opt('3_over_1p9x2', '3 / (1 + 9x²)'),
                    _opt('1_over_1p9x2', '1 / (1 + 9x²)'),
                    _opt('3_over_1p3x2', '3 / (1 + 3x²)'),
                    _opt('3_over_sqrt', '3 / √(1 − 9x²)'),
                ),
            ),
            C12Item(
                'C12-05-Q4', 'Implicit differentiation', 'practice', 'fraction',
                'For the circle x² + y² = 25, find dy/dx at the point (3, 4).',
                'Differentiate both sides with respect to x; remember d/dx(y²) = 2y·(dy/dx).',
                '2x + 2y(dy/dx) = 0 ⇒ dy/dx = −x/y.',
                '2x + 2y·y′ = 0 se y′ = −x/y nikalo.',
                F(-3, 4),
                {
                    F(3, 4): 'Watch the negative sign when moving 2x to the right side.',
                    F(-4, 3): 'Divide −x by y, not −y by x.',
                },
                '2x + 2y(dy/dx) = 0 ⇒ dy/dx = −x/y. At (3, 4): dy/dx = −3/4.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-05-Q5', 'Changed context · Parametric 2nd derivative', 'transfer', 'fraction',
                'A curve is given parametrically by x = t² and y = t³. Find d²y/dx² at t = 2.',
                'First compute dy/dx = (dy/dt)/(dx/dt). Then differentiate with respect to t and divide by dx/dt again.',
                'dy/dx = 3t²/(2t) = 3t/2. Next, d²y/dx² = (3/2) ÷ (2t) = 3/(4t).',
                'Doosri baar differentiate karte waqt dx/dt = 2t se divide karna na bhoolo.',
                F(3, 8),
                {
                    F(3, 2): '3/2 is d/dt(dy/dx); divide once more by dx/dt = 2t.',
                    F(3, 4): 'Evaluate 3/(4t) at t = 2.',
                },
                'dx/dt = 2t, dy/dt = 3t² ⇒ dy/dx = 3t/2. Then d²y/dx² = d/dt(3t/2) ÷ (2t) = (3/2)/(2t) = 3/(4t). At t = 2: 3/8.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-05-Q6', 'Later recall · Exp & log', 'review', 'fraction',
                'Find f′(0) for f(x) = e^(3x) + ln(1 + 2x).',
                'Differentiate each term using chain rule, then substitute x = 0.',
                'f′(x) = 3e^(3x) + 2/(1 + 2x). Plug in x = 0.',
                'e⁰ = 1 hota hai. Dono chain rule terms jodo.',
                F(5),
                {
                    F(2): 'd/dx[e^(3x)] at x = 0 is 3e⁰ = 3, not 0.',
                    F(3): 'Include the derivative of ln(1 + 2x) at x = 0, which is 2.',
                },
                'f′(x) = 3e^(3x) + 2/(1 + 2x). At x = 0: f′(0) = 3(1) + 2/1 = 5.',
                placeholder='Whole number',
            ),
        ),
        'Continuity and differentiability covers continuity, chain rule, inverse trig, implicit, exp/log, logarithmic, and parametric second derivatives.',
        excluded_note='Rolle’s and Lagrange’s Mean Value Theorems are excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 6: Applications of Derivatives ───────────────────────
    _ch(
        'c12-ch06', 'u3', 'III', 'Calculus', 35, 6,
        'App. of Derivatives', 'Ch 6 · Applications of Derivatives', 'Part I', 'lemh1=6-6',
        'Rates of change, increasing/decreasing intervals, first & second derivative maxima/minima.',
        (
            'Rate of change connects two time derivatives via chain rule, e.g. dA/dt = 2πr · dr/dt for a circle.',
            'A differentiable function is strictly increasing where f′(x) > 0 and strictly decreasing where f′(x) < 0.',
            'At a critical point f′(c) = 0, the second derivative test says: f″(c) < 0 gives a local maximum, f″(c) > 0 gives a local minimum.',
        ),
        {
            'title': 'Worked example · Maxima/minima via second derivative',
            'problem': 'Find the local minimum value of f(x) = x² − 8x + 20.',
            'steps': (
                'f′(x) = 2x − 8 = 0 ⇒ critical point x = 4.',
                'f″(x) = 2 > 0, so x = 4 gives a local minimum.',
                'Local minimum value = f(4) = 16 − 32 + 20 = 4.',
            ),
        },
        (
            _obj('Related rates of change (dA/dt, marginal revenue)', 'covered'),
            _obj('Increasing & decreasing intervals', 'covered'),
            _obj('First & second derivative tests for extrema', 'covered'),
            _obj('Applied optimization (split sum for max product)', 'covered'),
            _obj('3D geometry optimization word problems', 'coming_next'),
        ),
        (
            C12Item(
                'C12-06-Q1', 'Rate of change of area', 'diagnostic', 'fraction',
                'A circle’s radius grows at dr/dt = 2 cm/s. When r = 5 cm, dA/dt = kπ cm²/s. Find k.',
                'Differentiate A = πr² with respect to t using the chain rule.',
                'dA/dt = 2πr · (dr/dt). Plug in r = 5 and dr/dt = 2, then read off the coefficient of π.',
                'dA/dt = 2πr · dr/dt. Sirf π ke saath wala number likho.',
                F(20),
                {
                    F(10): 'Remember the factor of 2 from differentiating r².',
                    F(50): 'Use 2r·dr/dt, not r²·dr/dt.',
                },
                'A = πr² ⇒ dA/dt = 2πr(dr/dt) = 2π(5)(2) = 20π cm²/s. Thus k = 20.',
                placeholder='Number k (coeff of π)',
            ),
            C12Item(
                'C12-06-Q2', 'Increasing interval', 'diagnostic', 'choice',
                'On which interval is f(x) = x² − 6x + 5 strictly increasing?',
                'Compute f′(x) and solve f′(x) > 0.',
                'f′(x) = 2x − 6 > 0 gives x > 3.',
                'f′(x) > 0 solve karke interval nikalo.',
                'x_gt_3',
                {
                    'x_lt_3': 'For x < 3, f′(x) is negative, so f is strictly decreasing.',
                    'x_gt_5': '5 is a root of f(x), not the critical point.',
                    'x_gt_6': 'Divide 6 by 2 when solving 2x − 6 > 0.',
                },
                'f′(x) = 2x − 6. Setting f′(x) > 0 yields 2x > 6 ⇒ x > 3, i.e., (3, ∞).',
                options=(
                    _opt('x_gt_3', '(3, ∞)'),
                    _opt('x_lt_3', '(−∞, 3)'),
                    _opt('x_gt_5', '(5, ∞)'),
                    _opt('x_gt_6', '(6, ∞)'),
                ),
            ),
            C12Item(
                'C12-06-Q3', 'Local maximum value', 'diagnostic', 'fraction',
                'Find the local maximum value of f(x) = −x² + 4x + 7.',
                'Set f′(x) = 0 to find x, check f″(x) < 0, then substitute x back into f(x).',
                'f′(x) = −2x + 4 = 0 ⇒ x = 2. Evaluate f(2).',
                'Critical point x = 2 ko wapas f(x) mein daalo.',
                F(11),
                {
                    F(2): '2 is the location x of the maximum; the question asks for the value f(2).',
                    F(19): 'Check the sign: −(2²) = −4, not +4.',
                },
                'f′(x) = −2x + 4 = 0 ⇒ x = 2. Since f″(x) = −2 < 0, x = 2 is a maximum. f(2) = −4 + 8 + 7 = 11.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-06-Q4', 'Max product optimization', 'practice', 'tuple',
                'Split 16 into two non-negative numbers whose product is maximum. Enter (a, b).',
                'Write P(x) = x(16 − x) = 16x − x² and find where P′(x) = 0.',
                '16 − 2x = 0 ⇒ x = 8, and the other number is 16 − 8.',
                'Product x(16 − x) ko differentiate karke zero rakho.',
                (F(8), F(8)),
                {},
                'P(x) = 16x − x² ⇒ P′(x) = 16 − 2x = 0 ⇒ x = 8. P″(x) = −2 < 0 confirms a maximum. Both numbers are 8.',
                tuple_labels=('a', 'b'),
            ),
            C12Item(
                'C12-06-Q5', 'Changed context · Marginal revenue', 'transfer', 'fraction',
                'Total revenue (in ₹) from selling x units is R(x) = 3x² + 36x + 5. Find the marginal revenue at x = 5.',
                'Marginal revenue is the instantaneous rate of change R′(x).',
                'R′(x) = 6x + 36. Evaluate at x = 5.',
                'Marginal revenue = R′(x). x = 5 put karo.',
                F(66),
                {
                    F(260): '260 is total revenue R(5), not marginal revenue R′(5).',
                    F(30): 'Remember to add the constant term 36 in R′(x).',
                },
                'MR = R′(x) = 6x + 36. At x = 5: MR = 6(5) + 36 = 30 + 36 = ₹66.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-06-Q6', 'Later recall · 2nd derivative test', 'review', 'choice',
                'If f′(c) = 0 and f″(c) > 0 at a critical point c, what does the second derivative test tell us?',
                'Picture a curve curving upward (concave up) with a flat tangent at c.',
                'f″(c) > 0 means the slope is increasing from negative to positive through c.',
                'Curve upar ki taraf ghoom raha ho to bottom par minimum milta hai.',
                'local_min',
                {
                    'local_max': 'f″(c) < 0 gives a local maximum, not > 0.',
                    'inflection': 'An inflection check is only needed when f″(c) = 0.',
                    'inconclusive': 'The test is inconclusive only when f″(c) = 0.',
                },
                'When f′(c) = 0 and f″(c) > 0, the curve is concave up at c, so f attains a local minimum at x = c.',
                options=(
                    _opt('local_min', 'Local minimum at c'),
                    _opt('local_max', 'Local maximum at c'),
                    _opt('inflection', 'Guaranteed point of inflection'),
                    _opt('inconclusive', 'Test is inconclusive'),
                ),
            ),
        ),
        'Applications of derivatives covers rate of change, increasing/decreasing functions, and maxima/minima using first and second derivative tests.',
        excluded_note='Tangents, normals, and differential approximations are excluded from the current CBSE 041 syllabus.',
    ),

    # ── Chapter 7: Integrals ─────────────────────────────────────────
    _ch(
        'c12-ch07', 'u3', 'III', 'Calculus', 35, 7,
        'Integrals', 'Ch 7 · Integrals', 'Part II', 'lemh2=1-7',
        'Substitution, partial fractions, integration by parts, standard families, FTC & definite properties.',
        (
            'Indefinite integration reverses differentiation: ∫xⁿ dx = xⁿ⁺¹/(n+1) + C (n ≠ −1).',
            'Key methods: substitution, partial fractions for rational expressions, and integration by parts ∫u v dx = u∫v dx − ∫(u′∫v dx) dx.',
            'Fundamental Theorem of Calculus: ∫ₐᵇ f(x) dx = F(b) − F(a). For an odd function f(−x) = −f(x), ∫₋ₐᵃ f(x) dx = 0.',
        ),
        {
            'title': 'Worked example · Definite integral by FTC',
            'problem': 'Evaluate ∫₀¹ (4x³ + 2x) dx.',
            'steps': (
                'Antiderivative: F(x) = x⁴ + x².',
                'Evaluate F(1) = 1 + 1 = 2 and F(0) = 0.',
                'Subtract: F(1) − F(0) = 2 − 0 = 2.',
            ),
        },
        (
            _obj('Definite integrals via Fundamental Theorem of Calculus', 'covered'),
            _obj('Standard form ∫ dx/(x² + a²)', 'covered'),
            _obj('Integration by parts (∫ x eˣ dx)', 'covered'),
            _obj('Definite symmetry property for odd functions', 'covered'),
            _obj('Partial fraction decomposition constants', 'covered'),
            _obj('All 9 quadratic/radical standard integral families', 'coming_next'),
        ),
        (
            C12Item(
                'C12-07-Q1', 'FTC evaluation', 'diagnostic', 'fraction',
                'Evaluate the definite integral ∫₀² (3x² + 2x) dx.',
                'Find the antiderivative of 3x² + 2x first.',
                'Antiderivative is x³ + x². Evaluate at x = 2 minus x = 0.',
                'Antiderivative x³ + x² mein upper limit minus lower limit lagao.',
                F(12),
                {
                    F(8): 'Remember to add the x² term at x = 2.',
                    F(16): '∫ 3x² dx is x³, not 3x³/2.',
                },
                '∫₀² (3x² + 2x) dx = [x³ + x²]₀² = (2³ + 2²) − 0 = 8 + 4 = 12.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-07-Q2', 'Standard form ∫ dx/(x² + a²)', 'diagnostic', 'choice',
                'Evaluate ∫ 1/(x² + 9) dx (omitting the constant + C).',
                'Write 9 as a² so a = 3, then apply the standard formula ∫ dx/(x² + a²).',
                'The formula is (1/a) tan⁻¹(x/a) + C.',
                'a = 3 hai. (1/a) tan⁻¹(x/a) lagao.',
                '1_3_atan_x_3',
                {
                    'atan_x_3': 'Do not forget the 1/a = 1/3 factor in front.',
                    '1_9_atan_x_3': 'Use 1/a = 1/3, not 1/a² = 1/9.',
                    'ln_x2p9': 'That would need a 2x factor in the numerator.',
                },
                'Here a² = 9 ⇒ a = 3. Applying ∫ dx/(x² + a²) = (1/a) tan⁻¹(x/a) + C gives (1/3) tan⁻¹(x/3).',
                options=(
                    _opt('1_3_atan_x_3', '(1/3) tan⁻¹(x/3)'),
                    _opt('atan_x_3', 'tan⁻¹(x/3)'),
                    _opt('1_9_atan_x_3', '(1/9) tan⁻¹(x/3)'),
                    _opt('ln_x2p9', 'ln(x² + 9)'),
                ),
            ),
            C12Item(
                'C12-07-Q3', 'Integration by parts', 'diagnostic', 'choice',
                'Evaluate ∫ x·eˣ dx (omitting + C).',
                'Choose u = x and dv = eˣ dx so u′ simplifies to 1.',
                'u∫v dx − ∫(u′∫v dx) dx = x eˣ − ∫ eˣ dx.',
                'u = x aur v = eˣ le kar by parts lagao.',
                'ex_xminus1',
                {
                    'ex_xplus1': 'The parts formula has a minus sign: x eˣ − eˣ.',
                    'x2_ex': 'Power rule does not apply to a product with eˣ.',
                    'ex_only': 'Differentiating eˣ alone misses the x factor.',
                },
                'Let u = x, v = eˣ. Then ∫ x eˣ dx = x eˣ − ∫ 1·eˣ dx = x eˣ − eˣ + C = eˣ(x − 1) + C.',
                options=(
                    _opt('ex_xminus1', 'eˣ(x − 1)'),
                    _opt('ex_xplus1', 'eˣ(x + 1)'),
                    _opt('x2_ex', '(x²/2)eˣ'),
                    _opt('ex_only', 'eˣ'),
                ),
            ),
            C12Item(
                'C12-07-Q4', 'Symmetry property', 'practice', 'fraction',
                'Evaluate ∫₋₃³ (x³ + 4x) dx using definite integral symmetry.',
                'Test f(−x) compared to f(x).',
                'f(−x) = −x³ − 4x = −f(x), so f is an odd function on [−3, 3].',
                'Check karo f(−x) = −f(x) hai kya. Odd function ka symmetric integral?',
                F(0),
                {
                    F(36): 'For odd functions, negative and positive halves cancel completely.',
                    F(18): 'Check the sign on [−3, 0].',
                },
                'f(x) = x³ + 4x satisfies f(−x) = −f(x) (odd function). Over the symmetric interval [−3, 3], the areas cancel, giving 0.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-07-Q5', 'Changed context · Partial fractions', 'transfer', 'choice',
                'Write 1 / ((x − 1)(x + 2)) = A/(x − 1) + B/(x + 2). What are (A, B)?',
                'Multiply through by (x − 1)(x + 2) to get 1 = A(x + 2) + B(x − 1).',
                'Plug in x = 1 to find A, then x = −2 to find B.',
                'x = 1 aur x = −2 put karke A aur B nikalo.',
                '1_3_neg_1_3',
                {
                    'neg_1_3_1_3': 'Check x = 1: 1 = A(3) ⇒ A = +1/3.',
                    '1_neg_1': 'Don’t forget to divide by 3 after substituting.',
                    '1_3_1_3': 'Adding two positive terms gives 2x + 1 in the numerator, not 1.',
                },
                '1 = A(x + 2) + B(x − 1). At x = 1: 1 = 3A ⇒ A = 1/3. At x = −2: 1 = −3B ⇒ B = −1/3.',
                options=(
                    _opt('1_3_neg_1_3', 'A = 1/3, B = −1/3'),
                    _opt('neg_1_3_1_3', 'A = −1/3, B = 1/3'),
                    _opt('1_neg_1', 'A = 1, B = −1'),
                    _opt('1_3_1_3', 'A = 1/3, B = 1/3'),
                ),
            ),
            C12Item(
                'C12-07-Q6', 'Later recall · Radical integral', 'review', 'fraction',
                'Evaluate ∫₁⁴ (1 / √x) dx.',
                'Rewrite 1/√x as x^(−1/2) and apply the power rule.',
                'Antiderivative is 2√x. Compute 2√4 − 2√1.',
                '1/√x ka antiderivative 2√x hota hai.',
                F(2),
                {
                    F(1): 'Remember the coefficient 2 in ∫ x^(−1/2) dx = 2x^(1/2).',
                    F(4): 'Subtract the lower limit value 2√1 = 2.',
                },
                '∫₁⁴ x^(−1/2) dx = [2√x]₁⁴ = 2(2) − 2(1) = 4 − 2 = 2.',
                placeholder='Exact number',
            ),
        ),
        'Integrals covers antiderivatives, substitution, partial fractions, integration by parts, standard forms, FTC, and definite integral properties.',
        excluded_note='Definite integral as the limit of a sum is excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 8: Application of Integrals ──────────────────────────
    _ch(
        'c12-ch08', 'u3', 'III', 'Calculus', 35, 8,
        'App. of Integrals', 'Ch 8 · Application of Integrals', 'Part II', 'lemh2=2-7',
        'Area under simple curves: lines, circles, parabolas, and ellipses in standard form.',
        (
            'For y ≥ 0 on [a, b], the area between the curve y = f(x) and the x-axis is ∫ₐᵇ f(x) dx.',
            'Standard circle x² + y² = r² has total area πr² (one quadrant = πr²/4).',
            'Standard ellipse x²/a² + y²/b² = 1 has total area πab.',
        ),
        {
            'title': 'Worked example · Area under a parabola',
            'problem': 'Find the area bounded by y = 3x², x-axis, and x = 2 (x ≥ 0).',
            'steps': (
                'Set up integral: A = ∫₀² 3x² dx.',
                'Antiderivative: [x³]₀².',
                'Evaluate: 2³ − 0³ = 8 sq units.',
            ),
        },
        (
            _obj('Area under a straight line', 'covered'),
            _obj('Area under a parabola y = x² and y² = 4ax', 'covered'),
            _obj('Area of standard circle quadrant', 'covered'),
            _obj('Area of standard ellipse x²/a² + y²/b² = 1', 'covered'),
            _obj('Composite line + curve sketching problems', 'coming_next'),
        ),
        (
            C12Item(
                'C12-08-Q1', 'Area under line y = 2x', 'diagnostic', 'fraction',
                'Find the area bounded by the line y = 2x, the x-axis, and x = 3 (for x ≥ 0).',
                'Integrate 2x from 0 to 3 (or check the triangle area ½·base·height).',
                'Base = 3, height = 2(3) = 6.',
                '∫₀³ 2x dx nikalo ya triangle area check karo.',
                F(9),
                {
                    F(18): 'Divide base × height by 2 (or integrate x² not 2x²).',
                    F(6): 'Height is 6; multiply by base 3 and divide by 2.',
                },
                'A = ∫₀³ 2x dx = [x²]₀³ = 9 sq units. Triangle check: ½ × 3 × 6 = 9.',
                placeholder='Exact number',
                diagram={'type': 'area', 'shape': 'line'},
            ),
            C12Item(
                'C12-08-Q2', 'Area under y = x²', 'diagnostic', 'fraction',
                'Find the area bounded by y = x², the x-axis, and the lines x = 0 and x = 3.',
                'Compute ∫₀³ x² dx.',
                'Antiderivative is x³/3. Evaluate at x = 3.',
                'x³/3 mein upper limit 3 rakho.',
                F(9),
                {
                    F(27): 'Remember to divide x³ by 3.',
                    F(3): '3³ = 27, divided by 3 gives 9.',
                },
                'A = ∫₀³ x² dx = [x³/3]₀³ = 27/3 = 9 sq units.',
                placeholder='Exact number',
                diagram={'type': 'area', 'shape': 'parabola'},
            ),
            C12Item(
                'C12-08-Q3', 'Circle quadrant area', 'diagnostic', 'fraction',
                'The first-quadrant area of the circle x² + y² = 16 is kπ sq units. Find k.',
                'Here r² = 16. A full circle has area πr², so one quadrant is one quarter of that.',
                'Compute (1/4) × 16.',
                'Poora circle πr² hai. First quadrant uska 1/4 hoga.',
                F(4),
                {
                    F(16): '16π is the entire circle; one quadrant is one-fourth.',
                    F(8): '8π is a semicircle (two quadrants).',
                },
                'r = 4, so total area = π(4²) = 16π. First quadrant area = 16π/4 = 4π sq units ⇒ k = 4.',
                placeholder='Number k (coeff of π)',
                diagram={'type': 'area', 'shape': 'circle'},
            ),
            C12Item(
                'C12-08-Q4', 'Standard ellipse area', 'practice', 'fraction',
                'The total area enclosed by the ellipse x²/9 + y²/4 = 1 is kπ sq units. Find k.',
                'Compare with x²/a² + y²/b² = 1 to read a and b (not a² and b²).',
                'a = 3, b = 2. Total area = πab.',
                'a² = 9 aur b² = 4 hai, to a = 3, b = 2. Area = πab.',
                F(6),
                {
                    F(36): 'Take square roots first: a = 3 and b = 2, not 9 and 4.',
                    F(3): 'Total area is 4 quadrants = πab = 6π, not 3π.',
                },
                'From x²/9 + y²/4 = 1, a = 3 and b = 2. Total area = 4∫₀³ (2/3)√(9 − x²) dx = πab = 6π ⇒ k = 6.',
                placeholder='Number k (coeff of π)',
                diagram={'type': 'area', 'shape': 'ellipse'},
            ),
            C12Item(
                'C12-08-Q5', 'Changed context · Parabola y² = 4x', 'transfer', 'fraction',
                'Find the first-quadrant area bounded by y² = 4x, the x-axis, and x = 4.',
                'In quadrant I, y = +√(4x) = 2√x. Integrate from x = 0 to x = 4.',
                '∫ 2x^(1/2) dx = (4/3) x^(3/2). Evaluate at x = 4.',
                'y = 2√x ko 0 se 4 tak integrate karo.',
                F(32, 3),
                {
                    F(64, 3): '64/3 is the area across both quadrants I and IV.',
                    F(16, 3): 'Don’t forget the factor of 2 in y = 2√x.',
                },
                'In quadrant I, y = 2√x. A = ∫₀⁴ 2x^(1/2) dx = [2 · (2/3) x^(3/2)]₀⁴ = (4/3)(8) = 32/3 sq units.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-08-Q6', 'Later recall · Triangle region', 'review', 'fraction',
                'Find the area under y = 4 − x above the x-axis for 0 ≤ x ≤ 4.',
                'Integrate (4 − x) from 0 to 4, or notice the triangle intercepts (4, 0) and (0, 4).',
                '∫₀⁴ (4 − x) dx = [4x − x²/2]₀⁴.',
                '4x − x²/2 mein 4 daalo.',
                F(8),
                {
                    F(16): 'Remember to divide the triangle product 4 × 4 by 2.',
                },
                'A = ∫₀⁴ (4 − x) dx = [4x − x²/2]₀⁴ = 16 − 8 = 8 sq units.',
                placeholder='Exact number',
            ),
        ),
        'Application of integrals finds the area under simple curves: lines, circles, parabolas, and ellipses in standard form.',
    ),

    # ── Chapter 9: Differential Equations ────────────────────────────
    _ch(
        'c12-ch09', 'u3', 'III', 'Calculus', 35, 9,
        'Diff. Equations', 'Ch 9 · Differential Equations', 'Part II', 'lemh2=3-7',
        'Order, degree, general/particular solutions, separable, homogeneous & linear ODEs.',
        (
            'Order is the highest derivative present. Degree is the exponent of that highest derivative once the equation is a polynomial in derivatives.',
            'Separable equations isolate f(y) dy = g(x) dx and integrate both sides.',
            'For linear dy/dx + Py = Q, the integrating factor is IF = e^(∫P dx). For dx/dy + Px = Q, IF = e^(∫P dy).',
        ),
        {
            'title': 'Worked example · Integrating factor',
            'problem': 'Find the integrating factor of dy/dx + 3y = 6x.',
            'steps': (
                'Identify P(x) = 3 (the coefficient of y).',
                'Integrate: ∫P dx = ∫3 dx = 3x.',
                'IF = e^(∫P dx) = e^(3x).',
            ),
        },
        (
            _obj('Order and degree of differential equations', 'covered'),
            _obj('When degree is not defined', 'covered'),
            _obj('Separable equations & particular solution', 'covered'),
            _obj('Integrating factor for dy/dx + Py = Q & dx/dy + Px = Q', 'covered'),
            _obj('Identifying homogeneous first-order ODEs', 'covered'),
            _obj('Full homogeneous & linear general-solution drills', 'coming_next'),
        ),
        (
            C12Item(
                'C12-09-Q1', 'Order and degree', 'diagnostic', 'tuple',
                'For (d²y/dx²)³ + (dy/dx)² + y = 0, enter (order, degree).',
                'Find the highest derivative first; its power is the degree.',
                'Highest derivative is d²y/dx² (order 2), raised to power 3.',
                'Sabse bada derivative d²y/dx² hai; uski power degree hai.',
                (F(2), F(3)),
                {
                    (F(3), F(2)): 'Order comes first (2), degree comes second (3).',
                    (F(2), F(2)): 'Look at the exponent on d²y/dx², not on dy/dx.',
                },
                'The highest-order derivative is d²y/dx² (order = 2). The equation is a polynomial in derivatives, and the power on d²y/dx² is 3 (degree = 3).',
                tuple_labels=('order', 'degree'),
            ),
            C12Item(
                'C12-09-Q2', 'Undefined degree', 'diagnostic', 'choice',
                'What is the degree of dy/dx + sin(dy/dx) = 0?',
                'Check whether the equation is a polynomial in the derivative dy/dx.',
                'sin(dy/dx) is transcendental, not a polynomial term.',
                'Agar derivative sin/cos/e ke andar ho to polynomial nahi banta.',
                'not_defined',
                {
                    'deg_1': 'Because of sin(dy/dx), the equation is not a polynomial in derivatives.',
                    'deg_0': 'Order is 1, and degree is not defined here.',
                    'deg_2': 'You cannot assign a finite polynomial degree to sin(dy/dx).',
                },
                'Because dy/dx appears inside sin(·), the differential equation cannot be expressed as a polynomial in derivatives. Therefore its degree is not defined.',
                options=(
                    _opt('not_defined', 'Not defined'),
                    _opt('deg_1', '1'),
                    _opt('deg_0', '0'),
                    _opt('deg_2', '2'),
                ),
            ),
            C12Item(
                'C12-09-Q3', 'Integrating factor (dy/dx)', 'diagnostic', 'choice',
                'Find the integrating factor (IF) of dy/dx + 2y = eˣ.',
                'Match with dy/dx + Py = Q to read P(x).',
                'P(x) = 2, so IF = e^(∫2 dx).',
                'P = 2 hai, IF = e^(∫P dx) nikalo.',
                'e_2x',
                {
                    'e_x': 'The coefficient of y is 2, not 1.',
                    '2x': 'Remember to exponentiate: IF = e^(∫P dx).',
                    'e_neg2x': 'The sign before 2y is +, so P = +2.',
                },
                'Here P(x) = 2. Thus IF = e^(∫2 dx) = e^(2x).',
                options=(
                    _opt('e_2x', 'e^(2x)'),
                    _opt('e_x', 'eˣ'),
                    _opt('2x', '2x'),
                    _opt('e_neg2x', 'e^(−2x)'),
                ),
            ),
            C12Item(
                'C12-09-Q4', 'Separable particular solution', 'practice', 'choice',
                'Solve dy/dx = y/x subject to the initial condition y(1) = 3 (for x > 0).',
                'Separate variables: (1/y) dy = (1/x) dx and integrate both sides.',
                'ln|y| = ln|x| + C ⇒ y = kx. Use y(1) = 3 to find k.',
                'Variables alag karke integrate karo, phir y(1) = 3 put karo.',
                'y_eq_3x',
                {
                    'y_eq_x3': 'Integrating 1/x gives ln x, which yields a linear y = kx.',
                    'y_eq_x_plus_2': 'Check dy/dx = 1, whereas y/x = (x+2)/x ≠ 1.',
                    'y_eq_3_over_x': 'With a + sign in dy/dx = +y/x, y grows with x.',
                },
                'Separating gives dy/y = dx/x ⇒ ln y = ln x + ln k ⇒ y = kx. Using y(1) = 3 gives k = 3, so y = 3x.',
                options=(
                    _opt('y_eq_3x', 'y = 3x'),
                    _opt('y_eq_x_plus_2', 'y = x + 2'),
                    _opt('y_eq_3_over_x', 'y = 3/x'),
                    _opt('y_eq_x3', 'y = 3x³'),
                ),
            ),
            C12Item(
                'C12-09-Q5', 'Changed context · dx/dy form', 'transfer', 'choice',
                'Find the integrating factor of dx/dy + (1/y)x = y² (for y > 0).',
                'Match with the linear form dx/dy + P(y)·x = Q(y).',
                'Here P(y) = 1/y, so ∫P(y) dy = ln y.',
                'IF = e^(∫(1/y) dy) = e^(ln y).',
                'if_y',
                {
                    'if_lny': 'Simplify e^(ln y) = y.',
                    'if_1_over_y': 'The sign of P(y) = +1/y is positive.',
                    'if_y2': '∫(1/y) dy is ln y, not 2 ln y.',
                },
                'With P(y) = 1/y and y > 0: IF = e^(∫(1/y) dy) = e^(ln y) = y.',
                options=(
                    _opt('if_y', 'y'),
                    _opt('if_lny', 'ln y'),
                    _opt('if_1_over_y', '1/y'),
                    _opt('if_y2', 'y²'),
                ),
            ),
            C12Item(
                'C12-09-Q6', 'Later recall · Homogeneous ODE', 'review', 'choice',
                'Which of the following is a homogeneous differential equation of first order and first degree?',
                'Check which RHS can be written purely as a function of (y/x) (same degree in numerator and denominator).',
                'Replace x → kx and y → ky; the factor k cancels out in a homogeneous equation.',
                'x → kx aur y → ky rakho; jisme k cancel ho jaye wahi homogeneous hai.',
                'homog_xy',
                {
                    'not_homog_1': 'x² + y mixes degree 2 and degree 1.',
                    'not_homog_const': 'The constant +1 has degree 0 while x and y have degree 1.',
                    'not_homog_trig': 'sin(x) depends on x alone, not y/x.',
                },
                'For dy/dx = (x² + y²)/(xy), dividing numerator and denominator by x² yields (1 + (y/x)²)/(y/x), a pure function of y/x.',
                options=(
                    _opt('homog_xy', 'dy/dx = (x² + y²)/(xy)'),
                    _opt('not_homog_1', 'dy/dx = x² + y'),
                    _opt('not_homog_const', 'dy/dx = (x + y + 1)/x'),
                    _opt('not_homog_trig', 'dy/dx = sin(x) + y'),
                ),
            ),
        ),
        'Differential equations covers order, degree, general and particular solutions, separable, homogeneous, and linear first-order equations.',
    ),

    # ── Chapter 10: Vector Algebra ───────────────────────────────────
    _ch(
        'c12-ch10', 'u4', 'IV', 'Vectors and Three-Dimensional Geometry', 14, 10,
        'Vector Algebra', 'Ch 10 · Vector Algebra', 'Part II', 'lemh2=4-7',
        'Magnitude, direction cosines/ratios, section formula, dot product & cross product.',
        (
            'For a = a₁î + a₂ĵ + a₃k̂, magnitude |a| = √(a₁² + a₂² + a₃²) and direction cosines are aᵢ/|a|.',
            'Dot product: a · b = a₁b₁ + a₂b₂ + a₃b₃ = |a||b|cos θ. Projection of a on b is (a·b)/|b|.',
            'Cross product a × b is perpendicular to both a and b, with magnitude |a||b|sin θ (area of parallelogram).',
        ),
        {
            'title': 'Worked example · Scalar projection',
            'problem': 'Find the projection of a = 3î + 4ĵ on b = 3î + 4ĵ.',
            'steps': (
                'Dot product: a · b = 9 + 16 = 25.',
                'Magnitude: |b| = √(9 + 16) = 5.',
                'Projection = (a · b)/|b| = 25/5 = 5.',
            ),
        },
        (
            _obj('Magnitude & direction cosines/ratios', 'covered'),
            _obj('Dot product & scalar projection', 'covered'),
            _obj('Section formula for position vector', 'covered'),
            _obj('Cross product computation', 'covered'),
            _obj('Collinearity & triangle area proofs', 'coming_next'),
        ),
        (
            C12Item(
                'C12-10-Q1', 'Vector magnitude', 'diagnostic', 'fraction',
                'Find the magnitude |a| of the vector a = 3î − 4ĵ.',
                'Use |a| = √(a₁² + a₂²).',
                '3² + (−4)² = 9 + 16 = 25.',
                '√(3² + (−4)²) nikalo.',
                F(5),
                {
                    F(7): 'Square both components before adding; (−4)² is +16.',
                    F(25): 'Don’t forget the square root!',
                    F(-1): 'Magnitude is always non-negative.',
                },
                '|a| = √(3² + (−4)²) = √(9 + 16) = √25 = 5.',
                placeholder='Exact number',
                diagram={'type': 'vector2d', 'x': 3, 'y': -4},
            ),
            C12Item(
                'C12-10-Q2', 'Dot product', 'diagnostic', 'fraction',
                'Compute (2î + 3ĵ − k̂) · (î − 2ĵ + 4k̂).',
                'Multiply corresponding components and add them together.',
                '2(1) + 3(−2) + (−1)(4).',
                'i, j, k ke coefficients ko pairwise multiply karke add karo.',
                F(-8),
                {
                    F(8): 'Check the signs: 2 − 6 − 4 = −8.',
                    F(12): 'Subtract 6 and 4, don’t add them.',
                },
                '(2)(1) + (3)(−2) + (−1)(4) = 2 − 6 − 4 = −8.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-10-Q3', 'Section formula', 'diagnostic', 'tuple',
                'Find the position vector dividing A(1, 2, 3) and B(4, 5, 6) internally in ratio 1 : 2. Enter (x, y, z).',
                'Use (mB + nA) / (m + n) with m = 1, n = 2.',
                'Notice m = 1 multiplies B and n = 2 multiplies A!',
                'Ratio 1:2 hai to 2×A + 1×B ko 3 se divide karo.',
                (F(2), F(3), F(4)),
                {
                    (F(3), F(4), F(5)): 'That uses ratio 2:1 (swapping m and n).',
                },
                'P = (1·B + 2·A)/(1 + 2) = (4+2, 5+4, 6+6)/3 = (6, 9, 12)/3 = (2, 3, 4).',
                tuple_labels=('x', 'y', 'z'),
            ),
            C12Item(
                'C12-10-Q4', 'Cross product', 'practice', 'tuple',
                'Compute (î + 2ĵ) × (3ĵ + k̂). Enter its (î, ĵ, k̂) components.',
                'Expand the 3×3 determinant with rows (î, ĵ, k̂), (1, 2, 0), and (0, 3, 1).',
                'î(2·1 − 0) − ĵ(1·1 − 0) + k̂(1·3 − 0).',
                'Determinant expand karo; middle ĵ component mein minus sign lagao.',
                (F(2), F(-1), F(3)),
                {
                    (F(2), F(1), F(3)): 'Remember the minus sign on the ĵ cofactor.',
                },
                '(î + 2ĵ) × (3ĵ + k̂) = (2·1 − 0)î − (1·1 − 0)ĵ + (1·3 − 2·0)k̂ = 2î − ĵ + 3k̂.',
                tuple_labels=('î', 'ĵ', 'k̂'),
            ),
            C12Item(
                'C12-10-Q5', 'Changed context · Projection', 'transfer', 'fraction',
                'Find the scalar projection of a = 2î + 3ĵ + 6k̂ onto b = î + 2ĵ + 2k̂.',
                'Projection of a onto b equals (a · b) / |b|.',
                'a · b = 2 + 6 + 12 = 20 and |b| = √(1 + 4 + 4) = 3.',
                '(a·b) / |b| nikalo. Denominator mein |b| rakho, |a| nahi.',
                F(20, 3),
                {
                    F(20, 7): 'Divide by |b| = 3, not |a| = 7.',
                    F(20): '20 is the dot product; divide by |b| = 3.',
                },
                'a · b = 2(1) + 3(2) + 6(2) = 20. |b| = √(1 + 4 + 4) = 3. Projection = 20/3.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-10-Q6', 'Later recall · Direction cosine', 'review', 'fraction',
                'A vector has direction ratios (2, −1, 2). Find its first direction cosine l.',
                'Divide the first direction ratio by the vector’s magnitude.',
                'Magnitude = √(4 + 1 + 4) = 3.',
                'l = a / √(a² + b² + c²).',
                F(2, 3),
                {
                    F(2, 9): 'Divide by √9 = 3, not 9.',
                    F(2, 5): 'Add squares (4 + 1 + 4 = 9), not absolute values.',
                },
                '|r| = √(2² + (−1)² + 2²) = √9 = 3. Thus l = 2/3.',
                placeholder='Fraction or decimal',
            ),
        ),
        'Vectors covers scalars, magnitude, direction cosines/ratios, section formula, dot product, and cross product.',
        excluded_note='Scalar triple product of vectors is excluded from the current CBSE 041 syllabus.',
    ),

    # ── Chapter 11: Three-Dimensional Geometry ───────────────────────
    _ch(
        'c12-ch11', 'u4', 'IV', 'Vectors and Three-Dimensional Geometry', 14, 11,
        '3D Geometry', 'Ch 11 · Three-Dimensional Geometry', 'Part II', 'lemh2=5-7',
        'Direction ratios/cosines, vector & Cartesian line equations, skew lines, shortest distance & angles.',
        (
            'Direction ratios of a line joining P(x₁,y₁,z₁) and Q(x₂,y₂,z₂) are (x₂−x₁, y₂−y₁, z₂−z₁). Direction cosines satisfy l² + m² + n² = 1.',
            'Acute angle between lines with direction vectors b₁ and b₂ satisfies cos θ = |b₁ · b₂| / (|b₁||b₂|).',
            'Shortest distance between skew lines is |(a₂ − a₁) · (b₁ × b₂)| / |b₁ × b₂|.',
        ),
        {
            'title': 'Worked example · Shortest distance between parallel lines',
            'problem': 'Find the distance between r = (0, 0, 0) + λ(0, 0, 1) and r = (6, 8, 0) + μ(0, 0, 1).',
            'steps': (
                'Both lines run parallel to the z-axis with direction b = (0, 0, 1).',
                'a₂ − a₁ = (6, 8, 0), which is already perpendicular to b.',
                'Distance = √(6² + 8²) = √100 = 10 units.',
            ),
        },
        (
            _obj('Direction ratios of a line joining two points', 'covered'),
            _obj('Angle between two lines via direction ratios', 'covered'),
            _obj('Parallel vs skew line classification', 'covered'),
            _obj('Shortest distance (parallel & skew lines)', 'covered'),
            _obj('Direction cosine identity l² + m² + n² = 1', 'covered'),
            _obj('Vector/Cartesian line conversion drills', 'coming_next'),
        ),
        (
            C12Item(
                'C12-11-Q1', 'Direction ratios', 'diagnostic', 'tuple',
                'Find the direction ratios (x₂ − x₁, y₂ − y₁, z₂ − z₁) of the line from P(1, 2, 3) to Q(3, 6, 1).',
                'Subtract P’s coordinates from Q’s coordinates component-by-component.',
                '(3 − 1, 6 − 2, 1 − 3).',
                'Q ke coordinates mein se P ke coordinates ghatao.',
                (F(2), F(4), F(-2)),
                {
                    (F(-2), F(-4), F(2)): 'Compute Q − P, not P − Q.',
                },
                'DRs = (3 − 1, 6 − 2, 1 − 3) = (2, 4, −2).',
                tuple_labels=('dx', 'dy', 'dz'),
            ),
            C12Item(
                'C12-11-Q2', 'Angle between lines', 'diagnostic', 'fraction',
                'Find cos θ for the acute angle between lines with direction ratios (1, 0, 1) and (0, 1, 1).',
                'Use cos θ = |b₁ · b₂| / (|b₁| |b₂|).',
                'Dot product is 1; both magnitudes are √2.',
                'dot = 1, |b₁| = √2, |b₂| = √2. Multiply karke divide karo.',
                F(1, 2),
                {
                    F(1): 'Divide by |b₁||b₂| = √2 × √2 = 2.',
                    F(0): 'The z-components multiply to 1, not 0.',
                },
                'cos θ = |1·0 + 0·1 + 1·1| / (√2 · √2) = 1/2 (so θ = 60°).',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-11-Q3', 'Parallel vs skew', 'diagnostic', 'choice',
                'Lines L₁: r = a₁ + λ(1, 2, 3) and L₂: r = a₂ + μ(2, 4, 6) have (a₂ − a₁) not parallel to (1, 2, 3). How are they related?',
                'Compare the direction vectors b₁ = (1, 2, 3) and b₂ = (2, 4, 6).',
                'Since b₂ = 2b₁, the two lines point in the exact same direction.',
                'Direction vectors proportional hain, to lines parallel hongi.',
                'parallel',
                {
                    'skew': 'Skew lines are non-parallel AND non-intersecting.',
                    'intersecting': 'Distinct parallel lines never intersect.',
                    'perpendicular': 'Check dot product: 2 + 8 + 18 = 28 ≠ 0.',
                },
                'b₂ = 2b₁ shows the direction vectors are proportional. Since (a₂ − a₁) is not parallel to b₁, the lines are distinct parallel lines.',
                options=(
                    _opt('parallel', 'Parallel distinct lines'),
                    _opt('skew', 'Skew lines'),
                    _opt('intersecting', 'Intersecting lines'),
                    _opt('perpendicular', 'Perpendicular lines'),
                ),
            ),
            C12Item(
                'C12-11-Q4', 'Parallel line distance', 'practice', 'fraction',
                'Find the shortest distance between r = (1, 0, 0) + λ(1, 0, 0) and r = (1, 3, 4) + μ(1, 0, 0).',
                'Both lines are parallel to the x-axis. Look at the perpendicular offset (y, z).',
                'a₂ − a₁ = (0, 3, 4). Compute its magnitude.',
                '√(3² + 4²) nikalo.',
                F(5),
                {
                    F(7): 'Use the Euclidean norm √(3² + 4²), not 3 + 4.',
                    F(25): 'Take the square root of 25.',
                },
                'Direction b = (1, 0, 0) is along x. Vector a₂ − a₁ = (0, 3, 4) is perpendicular to b, so d = √(0 + 9 + 16) = 5.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-11-Q5', 'Changed context · Skew distance', 'transfer', 'fraction',
                'Find the shortest distance between skew lines r = (0, 0, 0) + λ(1, 0, 0) and r = (0, 2, 1) + μ(0, 1, 0).',
                'Use |(a₂ − a₁) · (b₁ × b₂)| / |b₁ × b₂|.',
                'b₁ × b₂ = î × ĵ = k̂ = (0, 0, 1). Dot it with a₂ − a₁ = (0, 2, 1).',
                'î × ĵ = k̂. Ab (0, 2, 1) ka z-component dekho.',
                F(1),
                {
                    F(2): 'The y-component is along the second line’s direction, not perpendicular to both.',
                    F(0): 'The two lines sit at z = 0 and z = 1, so they cannot intersect.',
                },
                'b₁ × b₂ = (0, 0, 1), |b₁ × b₂| = 1. (a₂ − a₁) · (b₁ × b₂) = (0, 2, 1)·(0, 0, 1) = 1. Shortest distance = 1.',
                placeholder='Exact number',
                diagram={'type': 'skew3d'},
            ),
            C12Item(
                'C12-11-Q6', 'Later recall · Direction cosine identity', 'review', 'fraction',
                'A line has direction cosines l = 3/5 and m = 4/5. What is n²?',
                'Use the fundamental identity l² + m² + n² = 1.',
                'Compute (3/5)² + (4/5)² = 9/25 + 16/25.',
                'l² + m² + n² = 1 lagao.',
                F(0),
                {
                    F(1): '9/25 + 16/25 already equals 1.',
                    F(1, 25): 'Check 9 + 16 = 25, so 25/25 = 1.',
                },
                'l² + m² + n² = 1 ⇒ 9/25 + 16/25 + n² = 1 ⇒ 1 + n² = 1 ⇒ n² = 0 (the line lies in the xy-plane).',
                placeholder='Exact number',
            ),
        ),
        'Three-dimensional geometry covers direction ratios and cosines, line equations, skew lines, shortest distance, and angle between two lines.',
        excluded_note='All plane topics (equations of planes, coplanar lines, line-plane angle, point-plane distance) are excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 12: Linear Programming ───────────────────────────────
    _ch(
        'c12-ch12', 'u5', 'V', 'Linear Programming', 5, 12,
        'Linear Programming', 'Ch 12 · Linear Programming', 'Part II', 'lemh2=6-7',
        'Objective function, constraints, bounded/unbounded/infeasible regions & corner-point method.',
        (
            'A linear programming problem optimizes (maximizes or minimizes) Z = ax + by subject to linear inequality constraints.',
            'For a bounded feasible region, the optimal value always occurs at one of its corner points (vertices).',
            'If a region is unbounded, check whether the open half-plane ax + by > M (max) or < m (min) shares any points with the feasible region.',
        ),
        {
            'title': 'Worked example · Corner-point test',
            'problem': 'Maximize Z = 2x + 3y for x + y ≤ 5, x ≥ 0, y ≥ 0.',
            'steps': (
                'Corner points of the triangle are (0, 0), (5, 0), and (0, 5).',
                'Evaluate Z: Z(0,0) = 0, Z(5,0) = 10, Z(0,5) = 15.',
                'Optimal maximum Z = 15 at (0, 5).',
            ),
        },
        (
            _obj('Maximizing Z over bounded feasible region', 'covered'),
            _obj('Finding the optimal corner vertex (x, y)', 'covered'),
            _obj('Minimizing Z with ≥ constraints', 'covered'),
            _obj('Recognizing infeasible regions', 'covered'),
            _obj('Unbounded feasibility optimality condition', 'covered'),
            _obj('Manual graph-paper plotting exercises', 'coming_next'),
        ),
        (
            C12Item(
                'C12-12-Q1', 'Maximize on a triangle', 'diagnostic', 'fraction',
                'Maximize Z = 3x + 4y subject to x + y ≤ 4, x ≥ 0, y ≥ 0.',
                'List the three corner points of the shaded region and evaluate Z at each.',
                'Vertices are (0, 0), (4, 0), and (0, 4).',
                'Teeno corner points (0,0), (4,0), (0,4) par Z nikalo.',
                F(16),
                {
                    F(12): 'Z(4, 0) = 12, which is smaller than Z(0, 4).',
                    F(14): 'Check Z(0, 4) = 0 + 16.',
                },
                'Z(0,0) = 0, Z(4,0) = 12, Z(0,4) = 16. The maximum value is Z = 16 at (0, 4).',
                placeholder='Exact number',
                diagram={'type': 'lpp', 'max_x': 5, 'max_y': 5, 'poly': [[0, 0], [4, 0], [0, 4]], 'opt': [0, 4]},
            ),
            C12Item(
                'C12-12-Q2', 'Optimal corner vertex', 'diagnostic', 'tuple',
                'For Z = 5x + 2y subject to x + y ≤ 6, x ≤ 4, x ≥ 0, y ≥ 0, enter the maximizing corner point (x, y).',
                'Find all four corners of the bounded quadrilateral.',
                'Test (0, 0), (4, 0), (4, 2), and (0, 6) in Z = 5x + 2y.',
                'Chaaron corners par Z calculate karke best vertex (x, y) likho.',
                (F(4), F(2)),
                {
                    (F(4), F(0)): 'At (4, 0), Z = 20. Moving up to (4, 2) increases Z to 24.',
                    (F(0), F(6)): 'At (0, 6), Z = 12 < 24.',
                },
                'Corners: Z(0,0) = 0, Z(4,0) = 20, Z(4,2) = 20 + 4 = 24, Z(0,6) = 12. Maximum occurs at (4, 2).',
                tuple_labels=('x', 'y'),
                diagram={'type': 'lpp', 'max_x': 7, 'max_y': 7, 'poly': [[0, 0], [4, 0], [4, 2], [0, 6]], 'opt': [4, 2]},
            ),
            C12Item(
                'C12-12-Q3', 'Minimize Z', 'diagnostic', 'fraction',
                'Minimize Z = 2x + 3y subject to x + y ≥ 5, x ≥ 1, y ≥ 2.',
                'Find the intersection vertices where x + y = 5 meets x = 1 and y = 2.',
                'Corners are (1, 4) and (3, 2). Evaluate Z at both.',
                '(1, 4) aur (3, 2) par Z check karo aur chhota value do.',
                F(12),
                {
                    F(14): 'Z(1, 4) = 2 + 12 = 14, which is larger than Z(3, 2).',
                    F(10): 'x ≥ 1 and y ≥ 2 force x + y ≥ 5; test (3, 2) gives 12.',
                },
                'Vertices: (1, 4) gives Z = 2 + 12 = 14; (3, 2) gives Z = 6 + 6 = 12. Since open half-plane 2x + 3y < 12 misses the region, minimum Z = 12.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-12-Q4', 'Infeasible region', 'practice', 'choice',
                'Consider the constraints x + y ≤ 2 and x + y ≥ 5 with x ≥ 0, y ≥ 0. What describes the feasible region?',
                'Can any single sum x + y be simultaneously at most 2 AND at least 5?',
                'The two parallel strips never overlap.',
                'Koi bhi number 2 se chhota aur 5 se bada ek saath nahi ho sakta.',
                'infeasible',
                {
                    'bounded': 'There are no common points at all to form a bounded polygon.',
                    'unbounded': 'The intersection of both half-planes is empty.',
                    'unique': 'Zero solutions exist.',
                },
                'No point (x, y) can satisfy both x + y ≤ 2 and x + y ≥ 5 simultaneously, so the problem is infeasible (empty feasible region).',
                options=(
                    _opt('infeasible', 'Infeasible (empty region)'),
                    _opt('bounded', 'Bounded polygon'),
                    _opt('unbounded', 'Unbounded region'),
                    _opt('unique', 'Single unique point'),
                ),
            ),
            C12Item(
                'C12-12-Q5', 'Changed context · 3-constraint LPP', 'transfer', 'fraction',
                'Maximize Z = 4x + y subject to x + y ≤ 50, 3x + y ≤ 90, x ≥ 0, y ≥ 0.',
                'Find the intersection of x + y = 50 and 3x + y = 90 by subtracting equations.',
                'Corners: (0, 0), (30, 0), (20, 30), and (0, 50). Test Z = 4x + y.',
                'Subtract karke (20, 30) nikalo, phir sab corners par Z check karo.',
                F(120),
                {
                    F(110): 'Z(20, 30) = 80 + 30 = 110; check Z(30, 0) too!',
                    F(50): 'Z(0, 50) = 50 is much smaller than Z(30, 0).',
                },
                '3x + y = 90 minus x + y = 50 gives 2x = 40 ⇒ (20, 30). Evaluating Z: (0,0)→0, (30,0)→120, (20,30)→110, (0,50)→50. Max Z = 120.',
                placeholder='Exact number',
            ),
            C12Item(
                'C12-12-Q6', 'Later recall · Unbounded check', 'review', 'choice',
                'In an unbounded feasible region, when does m (the smallest corner value of Z = ax + by) actually equal the minimum?',
                'Test the open half-plane ax + by < m against the feasible region.',
                'If no feasible point makes Z strictly less than m, then m is indeed the global minimum.',
                'Open half-plane ax + by < m ka feasible region ke saath koi common point nahi hona chahiye.',
                'no_open_half',
                {
                    'always': 'Unbounded regions can have Z decreasing toward −∞ with no minimum.',
                    'never': 'Unbounded regions can still have a finite minimum (like x + y ≥ 5, x, y ≥ 0).',
                    'only_origin': 'The minimum depends on the constraint boundaries, not just the origin.',
                },
                'For an unbounded region, m is the minimum value of Z if and only if the open half-plane ax + by < m has no points in common with the feasible region.',
                options=(
                    _opt('no_open_half', 'Open half-plane ax + by < m misses the feasible region'),
                    _opt('always', 'Always, at the smallest corner point'),
                    _opt('never', 'Never; unbounded regions have no optimum'),
                    _opt('only_origin', 'Only when (0, 0) is feasible'),
                ),
            ),
        ),
        'Linear programming covers objective functions, constraints, bounded/unbounded/infeasible regions, and optimal corner points.',
        excluded_note='Mathematical formulation of LPP word problems is excluded from current CBSE 041 exams.',
    ),

    # ── Chapter 13: Probability ──────────────────────────────────────
    _ch(
        'c12-ch13', 'u6', 'VI', 'Probability', 8, 13,
        'Conditional Prob. & Bayes', 'Ch 13 · Probability', 'Part II', 'lemh2=7-7',
        'Conditional probability, multiplication theorem, independence, total probability & Bayes’ theorem.',
        (
            'Conditional probability: P(A | B) = P(A ∩ B) / P(B), provided P(B) > 0.',
            'Events E and F are independent iff P(E ∩ F) = P(E) · P(F).',
            'Bayes’ theorem reverses conditional direction: P(Eᵢ | A) = [P(Eᵢ) P(A | Eᵢ)] / Σ P(Eⱼ) P(A | Eⱼ).',
        ),
        {
            'title': 'Worked example · Independence check',
            'problem': 'If P(A) = 1/3, P(B) = 3/4, and P(A ∩ B) = 1/4, are A and B independent?',
            'steps': (
                'Compute P(A) · P(B) = (1/3)(3/4) = 1/4.',
                'Compare with P(A ∩ B) = 1/4.',
                'Since they are equal, A and B are independent.',
            ),
        },
        (
            _obj('Conditional probability P(A | B)', 'covered'),
            _obj('Independence test P(E∩F) = P(E)P(F)', 'covered'),
            _obj('Law of total probability', 'covered'),
            _obj('Bayes’ theorem (two-branch & medical test)', 'covered'),
            _obj('Multiplication rule without replacement', 'covered'),
            _obj('3-branch Bayes word problems', 'coming_next'),
        ),
        (
            C12Item(
                'C12-13-Q1', 'Conditional probability', 'diagnostic', 'fraction',
                'Given P(A) = 1/2, P(B) = 1/3, and P(A ∩ B) = 1/6, find P(A | B).',
                'Use P(A | B) = P(A ∩ B) / P(B). Watch which probability goes in the denominator!',
                'Divide 1/6 by 1/3.',
                'Denominator mein P(B) = 1/3 rakho, P(A) nahi.',
                F(1, 2),
                {
                    F(1, 3): '1/3 is P(B | A), which divides by P(A) instead of P(B).',
                    F(1, 6): '1/6 is the joint probability P(A ∩ B), not conditional.',
                },
                'P(A | B) = P(A ∩ B) / P(B) = (1/6) / (1/3) = 3/6 = 1/2.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-13-Q2', 'Independence test', 'diagnostic', 'choice',
                'If P(E) = 2/5, P(F) = 1/2, and P(E ∩ F) = 1/5, are E and F independent?',
                'Multiply P(E) and P(F), then compare with P(E ∩ F).',
                '(2/5) × (1/2) = 2/10 = 1/5.',
                'P(E) × P(F) ko P(E ∩ F) se compare karo.',
                'yes_independent',
                {
                    'no_dependent': 'Compute (2/5) × (1/2) = 1/5, which equals P(E ∩ F).',
                    'mutually_exclusive': 'Mutually exclusive requires P(E ∩ F) = 0.',
                    'insufficient': 'You have all three numbers needed to test P(E ∩ F) = P(E)P(F).',
                },
                'P(E) · P(F) = (2/5)(1/2) = 1/5 = P(E ∩ F). Therefore E and F are independent events.',
                options=(
                    _opt('yes_independent', 'Yes, independent'),
                    _opt('no_dependent', 'No, dependent'),
                    _opt('mutually_exclusive', 'Mutually exclusive'),
                    _opt('insufficient', 'Not enough information'),
                ),
            ),
            C12Item(
                'C12-13-Q3', 'Total probability', 'diagnostic', 'fraction',
                'Bag A has 2 red and 3 blue balls. Bag B has 4 red and 1 blue ball. A bag is chosen at random, then one ball is drawn. Find P(Red).',
                'Add the two red paths: P(A)·P(Red | A) + P(B)·P(Red | B).',
                '(1/2)(2/5) + (1/2)(4/5).',
                'Dono bags ke red paths ko ½ se multiply karke jodo.',
                F(3, 5),
                {
                    F(6, 5): 'Remember to multiply each bag by its selection chance ½.',
                    F(1, 2): 'Both bags have 5 balls, total 6 red out of 10 = 3/5.',
                },
                'P(Red) = (1/2)(2/5) + (1/2)(4/5) = 1/5 + 2/5 = 3/5.',
                placeholder='Fraction or decimal',
                diagram={'type': 'bayes', 'a_label': 'Bag A (½)', 'b_label': 'Bag B (½)', 'pa_r': '2/5', 'pb_r': '4/5'},
            ),
            C12Item(
                'C12-13-Q4', 'Bayes’ theorem', 'practice', 'fraction',
                'Using the same bags (A: 2R/3B, B: 4R/1B, equally likely), given the drawn ball is red, find P(Bag B | Red).',
                'Divide Bag B’s red path by the total probability of red.',
                'Numerator = (1/2)(4/5) = 2/5. Denominator = 3/5.',
                'Bag B wala red path ÷ total P(Red).',
                F(2, 3),
                {
                    F(1, 3): '1/3 is P(Bag A | Red).',
                    F(2, 5): '2/5 is the joint probability P(B ∩ Red); divide by P(Red) = 3/5.',
                },
                'By Bayes’ theorem, P(B | Red) = P(B)·P(Red|B) / P(Red) = (2/5) / (3/5) = 2/3.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-13-Q5', 'Changed context · Without replacement', 'transfer', 'fraction',
                'Four cards are marked A, A, B, C. Two cards are drawn one after another without replacement. Find P(both are A).',
                'Use the multiplication rule: P(1st A) · P(2nd A | 1st A).',
                'After drawing one A, only 1 A remains out of 3 cards.',
                'Pehle 2/4, phir ek A hatne ke baad 1/3. Multiply karo.',
                F(1, 6),
                {
                    F(1, 4): 'Without replacement, the second draw has 3 cards and only 1 A left.',
                    F(1, 3): 'Multiply by the first draw probability 2/4 = 1/2.',
                },
                'P(A₁ ∩ A₂) = (2/4) × (1/3) = 2/12 = 1/6.',
                placeholder='Fraction or decimal',
            ),
            C12Item(
                'C12-13-Q6', 'Later recall · Bayes diagnostic test', 'review', 'fraction',
                'A condition affects P(D) = 1/10 of items. A test gives P(+ | D) = 4/5 and P(+ | D′) = 1/10. Find P(D | +).',
                'Compute both positive branches: D∩+ and D′∩+.',
                'True positive = (1/10)(4/5) = 8/100. False positive = (9/10)(1/10) = 9/100.',
                'D|+ = true positive ÷ (true positive + false positive).',
                F(8, 17),
                {
                    F(4, 5): '4/5 is P(+ | D), the reverse conditional probability!',
                    F(9, 17): '9/17 is P(D′ | +), the false-alarm probability.',
                    F(2, 25): '2/25 = 8/100 is P(D ∩ +); divide by P(+) = 17/100.',
                },
                'P(D ∩ +) = (1/10)(4/5) = 8/100. P(D′ ∩ +) = (9/10)(1/10) = 9/100. By Bayes’ theorem, P(D | +) = 8 / (8 + 9) = 8/17.',
                placeholder='Fraction or decimal',
            ),
        ),
        'Class 12 probability covers conditional probability, multiplication theorem, independence, total probability, and Bayes’ theorem.',
        excluded_note='Random variables, mean/variance, and binomial distribution are excluded from current CBSE 041 exams.',
    ),
)

C12_LESSONS = {ch.topic: ch for ch in C12_CHAPTERS}

# Natural-language keywords ONLY for Class 12 chapter matching (kept disjoint from Class 10!).
C12_KEYWORDS = {
    'c12-ch01': r'\b(?:relations?\s+and\s+functions?|equivalence\s+relations?|reflexive|symmetric|transitive|injective|surjective|one-one|onto)\b',
    'c12-ch02': r'\b(?:inverse\s+trig(?:onometric)?|principal\s+value\s+branch|arcsin|arccos|arctan)\b',
    'c12-ch03': r'\b(?:matrices|matrix|skew[- ]symmetric|invertible\s+matrix|transpose)\b',
    'c12-ch04': r'\b(?:determinants?|cofactors?|minors?|adjoint|collinear)\b',
    'c12-ch05': r'\b(?:continuity|differentiability|chain\s+rule|implicit|parametric|second[- ]order\s+derivative)\b',
    'c12-ch06': r'\b(?:applications?\s+of\s+derivatives?|maxima|minima|rate\s+of\s+change|increasing\s+and\s+decreasing|marginal\s+revenue)\b',
    'c12-ch07': r'\b(?:integrals?|integration|antiderivative|partial\s+fractions?|by\s+parts|fundamental\s+theorem)\b',
    'c12-ch08': r'\b(?:applications?\s+of\s+integrals?|area\s+under\s+(?:curve|parabola|ellipse|circle))\b',
    'c12-ch09': r'\b(?:differential\s+equations?|integrating\s+factor|separable|homogeneous\s+(?:equation|ode))\b',
    'c12-ch10': r'\b(?:vectors?|dot\s+product|cross\s+product|section\s+formula|projection)\b',
    'c12-ch11': r'\b(?:3d\s+geometry|three[- ]dimensional|skew\s+lines?|shortest\s+distance|direction\s+(?:cosines?|ratios?))\b',
    'c12-ch12': r'\b(?:linear\s+programming|lpp|feasible\s+region|objective\s+function|corner\s+point)\b',
    'c12-ch13': r'\b(?:conditional\s+probability|bayes(?:\x27|’|s)?\s+theorem|total\s+probability|independent\s+events?)\b',
}
