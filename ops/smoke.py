"""Run on the laptop, through the actual Tailscale Serve URL."""
import json
from http.client import HTTPConnection
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phone import identity

owner, host = identity()
origin = 'http://'+host


def request(method, path, headers, data=None, address=host):
    conn = HTTPConnection(address, timeout=6)
    try:
        conn.request(method,path,None if data is None else json.dumps(data),headers)
        r=conn.getresponse()
        return r.status,r.getheader('Set-Cookie'),r.read()
    finally:
        conn.close()


for headers in ({'Host':host},{'Host':host,'Tailscale-User-Login':'other@example.invalid'}):
    assert request('GET','/',headers,address='127.0.0.1:18766')[0]==404
assert request('GET','/',{'Host':'wrong.invalid','Tailscale-User-Login':owner},
               address='127.0.0.1:18766')[0]==404
assert request('POST','/api',{'Host':host,'Tailscale-User-Login':'other@example.invalid',
               'Content-Type':'application/json','Origin':origin,'X-Recall':'v2'},
               {'action':'state','topic':'mean'},address='127.0.0.1:18766')[0]==403
assert request('POST','/voice',{'Host':host,'Tailscale-User-Login':'other@example.invalid',
               'Content-Type':'application/json','Origin':origin,'X-Recall':'v2'},
               {'action':'study','text':'probability'},address='127.0.0.1:18766')[0]==403
print('Missing and foreign login, foreign POST and wrong host rejected on proxy backend')
status,cookie,html=request('GET','/',{})
print('Serve GET',status)
assert status==200 and b'Recall' in html and 'HttpOnly' in cookie and 'SameSite=Strict' in cookie
headers={'Cookie':cookie.split(';')[0],'Content-Type':'application/json','Origin':origin,'X-Recall':'v2'}
data={'topic':'probability','action':'state'}
assert request('POST','/api',{**headers,'Origin':'https://example.invalid'},data)[0]==403
assert request('POST','/api',{**headers,'X-Recall':''},data)[0]==403
assert request('POST','/voice',{**headers,'Origin':'https://example.invalid'},{'action':'study','text':'probability'})[0]==403
assert request('POST','/voice',{**headers,'X-Recall':''},{'action':'study','text':'probability'})[0]==403
print('Wrong origin and absent CSRF header rejected')
for action,extra in [('state',{}),('answer',dict(item='P1',answer='6/16')),('delete',{})]:
    status,_,body=request('POST','/api',headers,{**data,'action':action,**extra})
    print('Serve POST',action,status)
    assert status==200
    result=json.loads(body)
    if action=='state':
        assert result['mode']=='Offline mock'
    if action=='answer':
        assert result['attempts'][0]['correct']
    if action=='delete':
        assert result['deleted']
# Fetch a fresh session to verify mock /voice study, clip, adult plan preview/confirm, and HTTP live-voice rejection.
status,cookie,_=request('GET','/',{})
assert status==200
headers={'Cookie':cookie.split(';')[0],'Content-Type':'application/json','Origin':origin,'X-Recall':'v2'}
status,_,body=request('POST','/api',headers,data)
assert status==200
status,_,body=request('POST','/voice',headers,{'action':'study','text':'probability'})
assert status==200 and json.loads(body)['topic']=='probability'
status,_,body=request('POST','/voice',headers,{'action':'clip','line':'probability'})
assert status==200 and json.loads(body)['mime']=='audio/ogg'
status,_,body=request('POST','/voice',headers,{'action':'speak','consent':True,'line':'probability'})
assert status==400
status,_,body=request('POST','/voice',headers,{'action':'preview','role':'adult','text':'10 minutes probability, 1 question'})
assert status==200
token=json.loads(body)['token']
status,_,body=request('POST','/voice',headers,{'action':'confirm','role':'adult','token':token,'approved':True})
assert status==200 and json.loads(body)['value']['blocks'][0]['topic']=='probability'
status,_,_=request('POST','/listen',{**headers,'Content-Type':'audio/wav','X-Voice-Consent':'adult-send','X-Language':'en-IN'},None)
assert status==400
status,_,body=request('POST','/api',headers,{'topic':'probability','action':'delete'})
assert status==200 and json.loads(body)['deleted']
print('Serve /voice mock study, clip, adult plan, and HTTP live-voice rejection verified')
