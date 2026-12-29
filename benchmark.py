"""Deterministic fixtures, no model requests or learner-outcome claims."""
import tempfile
import os
from unittest.mock import patch
from memory import Memory
from lessons import LESSONS


def compare():
    with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,SARVAM_API_KEY=''):
        db = Memory(folder+'/fixture.sqlite')
        sid = db.session()

        def call(action, topic='probability', **args):
            return db.call(sid,dict(topic=topic,action=action,**args))

        call('answer',item='P1',answer='3/5')
        log=[]
        for text in ['steps','short']:
            p=call('preview',text=text)
            log.append(p['style'])
            call('confirm',token=p['token'])
        result={'off':[], 'append-only':log, 'current':call('state')['style'],
                'mean':call('state','mean')['style']}
        assert result=={'off':[], 'append-only':['guided','concise'],'current':'concise','mean':None}
        print(result)
        for raw in ('6/16','3/5','2/7'):
            print(raw,LESSONS['probability'].items[0].grade(raw))


if __name__=='__main__':
    compare()
