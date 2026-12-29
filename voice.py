"""Finite study requests, session-bound adult plans and explicit speech requests."""
import base64
import json
import os
import re
import secrets
import struct
import time
import unicodedata
import urllib.request
from pathlib import Path
def require(ok):
    if not ok:
        raise ValueError

MAX_WAV = 44 + 30*32000
TOPICS = {
    'probability': r'\b(?:probability|probabilities|chance|spinner|complement|coins?|dice)\b|प्रायिकता|संभावना|प्रोबेबिलिटी',
    'mean': r'\b(?:grouped mean|mean|statistics|average|class marks?)\b|माध्य|औसत|सांख्यिकी'
}
LINES = {
    'probability': 'Let’s study probability. Imagine a fair die. Two faces show numbers larger than four. Divide those two chances by all six faces. That gives one third. Now try a spinner.',
    'mean': 'For a grouped mean, each interval has a midpoint. Multiply each midpoint by its frequency. Add those products, then divide by the total frequency. Try it with two groups.',
    'complement': 'An event and its opposite cover all outcomes. If the chance of rain is one quarter, the chance of no rain is one minus one quarter, or three quarters.',
    'retry': 'Good try! Let’s look at it another way. Take your time.',
    'cheer': 'You got it! Can you explain why?',
    'count': 'Count every equally likely outcome. Which ones fit the question?',
    'weight': 'Find each midpoint first. Which group occurs more often?'
}


def clean(raw):
    require(isinstance(raw,str) and 0 < len(raw) <= 400)
    text=' '.join(''.join(c for c in raw if unicodedata.category(c)[0] in 'LMNPZ' or c.isspace()).split())
    require(text and any(c.isalpha() for c in text))
    return text


def topics(text, course=None):
    # Reject explicitly excluded CBSE 041 / unsupported subjects first.
    if re.search(r'\b(?:tangents?|normals?|approximations?|planes?|triple\s+product|binomial\s+distribution|random\s+variables?|bernoulli|history|physics|chemistry|biology|english|applied\s+maths)\b', text):
        raise ValueError
    if course == 'c12':
        from class12 import C12_KEYWORDS
        found = []
        for key, pattern in C12_KEYWORDS.items():
            m = re.search(pattern, text)
            if m:
                found.append((m.start(), key))
        # Inside Class 12 context, generic "probability" routes to c12-ch13 ONLY when not already matched.
        if not any(k == 'c12-ch13' for _, k in found):
            m = re.search(r'\bprobability\b|प्रायिकता|संभावना', text)
            if m:
                found.append((m.start(), 'c12-ch13'))
        result = sorted(found)
        require(result)
        return result
    # Default / Class 10 routing: only match Class 12 if an unmistakable Class 12 keyword appears.
    from class12 import C12_KEYWORDS
    c12_hits = sorted((m.start(), key) for key, pattern in C12_KEYWORDS.items() if (m := re.search(pattern, text)))
    if c12_hits:
        return c12_hits
    result=sorted((m.start(),key) for key,pattern in TOPICS.items() if (m:=re.search(pattern,text)))
    require(result and not re.search(r'\b(?:algebra|history|geometry|physics|chemistry|calculus|trigonometry|fractions|median|mode|biology|english|advanced|binomial)\b',text))
    return result


def draft(raw, course=None):
    text=clean(raw).lower()
    for i,word in enumerate('zero one two three four five six seven eight nine ten'.split()):
        text=re.sub(r'\b'+word+r'\b',str(i),text)
    entries=topics(text, course=course)
    from class12 import C12_KEYWORDS
    kw_map = {**TOPICS, **C12_KEYWORDS}
    if course == 'c12':
        kw_map['c12-ch13'] = C12_KEYWORDS['c12-ch13'] + r'|\bprobability\b|प्रायिकता|संभावना'
    blocks=[]
    for i,(pos,key) in enumerate(entries):
        match_topic=re.search(kw_map[key],text[pos:])
        prev_end=0
        if i:
            pm=re.search(kw_map[entries[i-1][1]],text[entries[i-1][0]:])
            prev_end=entries[i-1][0]+(pm.end() if pm else 0)
            pm_tail=re.match(r'\s*(?:for\s+)?\d+\s*(?:min(?:ute)?s?|मिनट)',text[prev_end:pos])
            if pm_tail:
                prev_end+=pm_tail.end()
        before=text[prev_end:pos]
        mins=re.findall(r'(\d+)\s*(?:min(?:ute)?s?|मिनट)',before)
        if not mins and match_topic:
            end=entries[i+1][0] if i+1<len(entries) else len(text)
            tail=text[pos+match_topic.end():end]
            after=re.match(r'\s*(?:for\s+)?(\d+)\s*(?:min(?:ute)?s?|मिनट)',tail)
            if after:
                mins=[after[1]]
        minutes=int(mins[-1]) if mins else 10
        require(1<=minutes<=60)
        blocks.append(dict(topic=key,minutes=minutes))
    match=re.search(r'(\d+)\s*(?:no[ -]?hint\s*)?(?:questions?|puzzles?|exercises?|सवाल)',text)
    count=int(match[1]) if match else 1
    max_q = 12 if course == 'c12' or any(b['topic'].startswith('c12-') for b in blocks) else 4
    require(1<=count<=max_q)
    style='visual' if re.search('visual|picture|चित्र',text) else 'concise' if re.search('concise|short|quick|brief|संक्षेप',text) else 'guided'
    resolved_course = course or ('c12' if blocks[0]['topic'].startswith('c12-') else 'c10')
    out = dict(blocks=blocks,count=count,style=style,independent=bool(re.search('no[ -]?hint|without hints|independent',text)),
               review=bool(re.search('review|tomorrow|revision|कल',text)))
    if resolved_course == 'c12':
        out['course'] = 'c12'
    return out


def structured_draft(data):
    from lessons import ALL_LESSONS, chapter_course
    course = data['course']
    require(course in ('c10', 'c12'))
    chapters = data['chapters']
    require(isinstance(chapters, list) and 1 <= len(chapters) <= 13)
    require(len(set(chapters)) == len(chapters))
    for ch in chapters:
        require(isinstance(ch, str) and ch in ALL_LESSONS and chapter_course(ch) == course)
    minutes = data['minutes']
    count = data['count']
    style = data['style']
    independent = data['independent']
    review = data['review']
    require(type(minutes) is int and 1 <= minutes <= 60)
    require(type(count) is int and 1 <= count <= 12)
    require(style in ('visual', 'guided', 'concise'))
    require(type(independent) is bool and type(review) is bool)
    blocks = [dict(topic=ch, minutes=minutes) for ch in chapters]
    return dict(course=course, blocks=blocks, count=count, style=style, independent=independent, review=review)


def setup(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS plans(
          s TEXT REFERENCES profiles ON DELETE CASCADE, v INTEGER, plan TEXT, PRIMARY KEY(s,v));
        CREATE TABLE IF NOT EXISTS plan_draft(
          s TEXT PRIMARY KEY REFERENCES profiles ON DELETE CASCADE, v INTEGER, plan TEXT, token TEXT, stamp INTEGER);
        CREATE TABLE IF NOT EXISTS speech_budget(stamp INTEGER);
    """)


def current(db,sid):
    row=db.execute('SELECT v,plan FROM plans WHERE s=? ORDER BY v DESC LIMIT 1',(sid,)).fetchone()
    return dict(version=row[0],value=json.loads(row[1])) if row else dict(version=0,value=None)


def plan(db,sid,data):
    from lessons import ALL_LESSONS, lesson_review_index
    action=data['action']
    require(data['role']=='adult')
    old=current(db,sid)
    v=old['version']
    now=int(time.time())
    if action=='preview':
        if 'chapters' in data:
            require(set(data)=={'action','role','course','chapters','minutes','count','style','independent','review'})
            proposal=structured_draft(data)
        else:
            require(set(data) in ({'action','role','text'}, {'action','role','text','course'}))
            course = data.get('course')
            if course is not None:
                require(course in ('c10', 'c12'))
            proposal=draft(data['text'], course=course)
        for block in proposal['blocks']:
            lesson = ALL_LESSONS[block['topic']]
            rev_idx = lesson_review_index(lesson)
            used=db.execute("SELECT count(*) FROM attempts WHERE s=? AND topic=? AND phase IN ('diagnostic','practice','transfer')",
                            (sid,block['topic'])).fetchone()[0]
            block['start']=used
            block['available']=max(0, rev_idx-used)
        require(proposal['count']<=sum(b['available'] for b in proposal['blocks']))
        for block in proposal['blocks']:
            block['assigned']=0
        for i in range(proposal['count']):
            available=[b for b in proposal['blocks'] if b['assigned']<b['available']]
            min(available,key=lambda b:b['assigned'])['assigned']+=1
        token=secrets.token_urlsafe(24)
        db.execute('INSERT OR REPLACE INTO plan_draft VALUES(?,?,?,?,?)',(sid,v,json.dumps(proposal),token,now))
        return dict(token=token,value=proposal,version=v)
    if action=='confirm':
        require(set(data)=={'action','role','token','approved'} and data['approved'] is True)
        row=db.execute('SELECT * FROM plan_draft WHERE s=?',(sid,)).fetchone()
        require(row and row['token']==data['token'] and row['v']==v and 0<=now-row['stamp']<300)
        value=row['plan']
        for block in json.loads(value)['blocks']:
            used=db.execute("SELECT count(*) FROM attempts WHERE s=? AND topic=? AND phase IN ('diagnostic','practice','transfer')",
                            (sid,block['topic'])).fetchone()[0]
            require(block['start']==used)
    else:
        require(action in ('undo','reset') and set(data)=={'action','role','version'} and
                type(data['version']) is int and v>0 and data['version']==v)
        prior=db.execute('SELECT plan FROM plans WHERE s=? AND v=?',(sid,v-1)).fetchone()
        value=prior[0] if action=='undo' and prior else 'null'
    db.execute('DELETE FROM plan_draft WHERE s=?',(sid,))
    db.execute('INSERT INTO plans VALUES(?,?,?)',(sid,v+1,value))
    return current(db,sid)


def validate_wav(blob):
    # A single canonical PCM data chunk, no file metadata or trailing payload.
    require(44+8000<=len(blob)<=MAX_WAV and len(blob)%2==0)
    fields=struct.unpack('<4sI4s4sIHHIIHH4sI',blob[:44])
    require(fields==(b'RIFF',len(blob)-8,b'WAVE',b'fmt ',16,1,1,16000,32000,2,16,b'data',len(blob)-44))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def provider(endpoint,body,mime):
    req=urllib.request.Request('https://api.sarvam.ai/'+endpoint,body,
        {'api-subscription-key':os.environ['SARVAM_API_KEY'],'Content-Type':mime})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=16) as result:
        return json.loads(result.read(2500000))


def transcribe(blob,language):
    require(language in ('hi-IN','en-IN'))
    boundary=secrets.token_hex(24)
    body=b''
    for k,v in [('model','saaras:v4'),('language_code',language),('mode','transcribe')]:
        body+=f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body+=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="clip.wav"\r\n'
           'Content-Type: audio/wav\r\n\r\n').encode()+blob+f'\r\n--{boundary}--\r\n'.encode()
    return clean(provider('speech-to-text',body,'multipart/form-data; boundary='+boundary)['transcript'])


TTS_MODEL = 'bulbul:v4-flash'
TTS_SPEAKER = 'ritu_en_edtech'
TTS_LANGUAGE = 'en-IN'
TTS_SAMPLE_RATE = 24000
TTS_PACE = 0.97


def synthesize(line):
    body=json.dumps(dict(text=LINES[line],model=TTS_MODEL,language_code=TTS_LANGUAGE,
                         speaker=TTS_SPEAKER,output_audio_codec='wav',
                         speech_sample_rate=TTS_SAMPLE_RATE,pace=TTS_PACE)).encode()
    audio=base64.b64decode(provider('text-to-speech',body,'application/json')['audios'][0],validate=True)
    require(audio.startswith(b'RIFF') and audio[8:12]==b'WAVE' and len(audio)>44)
    return audio


def reserve(db,now):
    db.execute('DELETE FROM speech_budget WHERE stamp<=?',(now-86400,))
    day,minute=db.execute('SELECT count(*),sum(stamp>?) FROM speech_budget',(now-60,)).fetchone()
    if day>=12 or (minute or 0)>=4:
        raise OverflowError
    db.execute('INSERT INTO speech_budget VALUES(?)',(now,))


def handle(store,sid,data,allow_live):
    action=data['action']
    with store.connect() as db:
        require(db.execute('SELECT 1 FROM profiles WHERE s=?',(sid,)).fetchone())
        if action=='study':
            require(set(data) in ({'action','text'}, {'action','text','course'}))
            course = data.get('course')
            if course is not None:
                require(course in ('c10', 'c12'))
            text=clean(data['text']).lower()
            if re.search(r'\bhint\b|clue|संकेत',text):
                return dict(intent='hint')
            choices=topics(text, course=course)
            require(len(choices)==1)
            key=choices[0][1]
            if key.startswith('c12-'):
                from class12 import C12_LESSONS
                ch = C12_LESSONS[key]
                return dict(intent='lesson',course='c12',topic=key,line=None,caption=ch.voice_script,has_clip=False)
            line='complement' if 'complement' in text else key
            return dict(intent='lesson',topic=key,line=line,caption=LINES[line],has_clip=True)
        if action in ('preview','confirm','reset','undo'):
            return plan(db,sid,data)
        if action=='clip':
            require(set(data)=={'action','line'} and data['line'] in LINES)
            path=Path('clips')/(data['line']+'.ogg')
            return dict(audio=base64.b64encode(path.read_bytes()).decode(),caption=LINES[data['line']],mime='audio/ogg')
        require(allow_live and os.getenv('SARVAM_API_KEY') and data.get('consent') is True)
        if action=='listen':
            require(set(data)=={'action','consent','audio','language'} and data['language'] in ('hi-IN','en-IN'))
            audio=data['audio']
            validate_wav(audio)
        else:
            require(action=='speak' and set(data)=={'action','consent','line'} and data['line'] in LINES)
        reserve(db,int(time.time()))
    if action=='listen':
        return dict(transcript=transcribe(audio,data['language']))
    return dict(audio=base64.b64encode(synthesize(data['line'])).decode(),mime='audio/wav',caption=LINES[data['line']])
