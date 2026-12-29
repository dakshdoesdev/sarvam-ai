"""Original Class X items. Fractions are exact, including decimal inputs."""
from dataclasses import dataclass
from fractions import Fraction as F
import re


@dataclass(frozen=True)
class Item:
    id: str
    prompt: str
    hint: str
    answer: F
    distractors: dict
    work: str

    def grade(self, raw):
        if not isinstance(raw, str) or not re.fullmatch(
                r'[+-]?(?:[0-9]{1,9}(?:/[0-9]{1,9}|\.[0-9]{1,9})?|\.[0-9]{1,9})', raw.strip()):
            raise ValueError
        try:
            value = F(raw.strip())
        except ZeroDivisionError:
            raise ValueError from None
        return value == self.answer, self.distractors.get(value)


@dataclass(frozen=True)
class Lesson:
    topic: str
    title: str
    source: str
    items: tuple


def spin(i, green, total, inverse=False):
    event = 'not green' if inverse else 'green'
    wanted = total-green if inverse else green
    signal = ({F(green,total): 'May have counted green instead of its complement.'}
              if inverse else {F(green,total-green): 'May have compared green with non-green instead of all wedges.'})
    return Item(f'P{i}', f'A fair spinner has {total} equal wedges. {green} are green. '
                f'What is the probability of landing on a wedge that is {event}?',
                'Subtract green from all wedges first.' if inverse else 'Count every wedge in the denominator.',
                F(wanted,total), signal,
                f'All {total} wedges are equally likely. ' +
                (f'{total} − {green} = {wanted} are not green. ' if inverse else '') +
                f'Divide favourable outcomes by all outcomes. {wanted}/{total} = {F(wanted,total)}.')


def mean(i, start, a, b):
    x, y = start+5, start+15
    weighted = x*a+y*b
    return Item(f'M{i}', f'Intervals [{start}, {start+10}) and [{start+10}, {start+20}) have frequencies '
                f'{a} and {b}. Estimate the grouped mean using class marks.',
                'Find both midpoints. Weight each by its frequency before dividing by total frequency.',
                F(weighted,a+b), {F(x+y,2): 'May have weighted both classes equally.'},
                f'Class marks are {x} and {y}. Weighted sum = {x} × {a} + {y} × {b} = {weighted}. '
                f'Estimated mean = {weighted} / {a+b} = {F(weighted,a+b)}.')


base = 'https://ncert.nic.in/textbook.php?jemh1='
LESSONS = {
    'probability': Lesson('probability','Probability',base+'14-14',
                          (spin(1,3,8),spin(2,2,7,True),spin(3,4,10),spin(4,3,11,True),spin(5,5,12))),
    'mean': Lesson('mean','Statistics · Grouped mean',base+'13-14',
                   (mean(1,0,3,1),mean(2,10,2,3),mean(3,20,1,4),mean(4,30,3,2),mean(5,0,1,3)))
}

# Keep old prompts for attempts that predate the trail.
from dataclasses import replace
LEGACY = {q.id:q for l in LESSONS.values() for q in l.items}
CHOICES = {
    'P1':['3/8','5/8','3/5','1/8'], 'P2':['2/7','1/7','5/7','2/5'],
    'P3':['3/5','2/5','2/3','1/5'], 'M1':['10','5','7.5','15'],
    'M2':['20','21','25','19'], 'M3':['35','30','32','33']
}
CHANGES = {
    'P4':('A bag contains 11 marbles. Three are green. Draw one uniformly at random. '
          'What is the chance it is not green?',
          'There are 11 − 3 = 8 non-green marbles. Each draw is equally likely, so the chance is 8/11.'),
    'P5':('Of 12 cards, five have stars. Choose one uniformly at random. What is the chance of a star?',
          'Five of the twelve equally likely cards have stars. The probability is 5/12.')
}
for key,lesson in LESSONS.items():
    updated=[]
    for item in lesson.items:
        if item.id in CHANGES:
            question,solution=CHANGES[item.id]
            item=replace(item,prompt=question,work=solution)
        if item.id in ('M4','M5'):
            context='Bus waits in minutes' if item.id=='M4' else 'Leaf lengths in centimetres'
            item=replace(item,prompt=context+'. '+item.prompt)
        updated.append(item)
    LESSONS[key]=replace(lesson,items=tuple(updated))


def clues(item):
    if item.id.startswith('M'):
        return ('Look for the centre of each interval.',
                'Multiply each midpoint by its frequency. Divide their sum by the total frequency.',
                'Har interval ka midpoint lo. Frequency se multiply karo, phir total frequency se divide karo.')
    if item.id=='P2':
        return ('Which wedges are outside the green group?',
                'Subtract the green count from the total. Keep all wedges in the denominator.',
                'Total mein se green hatao. Denominator mein saare wedges rakho.')
    return ('Which wedges count as a win?',
            'Count green for the numerator and all wedges for the denominator.',
            'Green wedges upar rakho. Neeche sab wedges ka count likho.')


from class12 import C12_LESSONS, COURSE_12_META, C12_KEYWORDS, C12Item, C12Lesson

COURSE_10_META = {
    'id': 'c10',
    'title': 'Class 10 · Maths',
    'short': 'Class 10',
    'session': 'NCERT',
    'source_url': 'https://ncert.nic.in/textbook.php?jemh1=14-14',
}

ALL_LESSONS = {**LESSONS, **C12_LESSONS}


def get_lesson(topic):
    return ALL_LESSONS[topic]


def chapter_course(topic):
    return 'c12' if topic in C12_LESSONS else 'c10'


def lesson_review_index(lesson):
    return lesson.review_index if isinstance(lesson, C12Lesson) else 4


def item_clues(item):
    if isinstance(item, C12Item):
        return (item.hint1, item.hint2, item.hint_hi)
    return clues(item)
