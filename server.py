import json
import realtime
import voice
import os
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from memory import Memory, require, unique

PORT = 8766


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body, cookie=None, html=False):
        self.send_response(status)
        self.send_header('Content-Type', ('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        if cookie is not None:
            age = 2592000 if cookie else 0
            self.send_header('Set-Cookie',self.cookie_name()+f'={cookie}; Path=/; HttpOnly; SameSite=Strict; Max-Age={age}'+('; Secure' if self.secure() else ''))
        self.end_headers()
        self.wfile.write(body if html else json.dumps(body).encode())

    def secure(self):
        return getattr(self.server,'tls_proxy',False)

    def cookie_name(self):
        return '__Host-recallvoice' if self.secure() else 'recall2'

    def cookie(self):
        jar = SimpleCookie()
        jar.load(self.headers.get('Cookie',''))
        return jar[self.cookie_name()].value if self.cookie_name() in jar else None

    def host(self):
        return getattr(self.server, 'public_host', f'127.0.0.1:{self.server.server_port}')

    def authorized(self):
        if self.headers.get_all('Host') != [self.host()]:
            return False
        owner = getattr(self.server, 'owner', None)
        return owner is None or (bool(owner) and self.headers.get_all('Tailscale-User-Login') == [owner])

    def do_GET(self):
        if self.authorized() and self.path in ('/Nunito.ttf','/trail.css','/trail.js','/voice.js','/voice.css'):
            mime={'/voice.js':'text/javascript','/voice.css':'text/css','/Nunito.ttf':'font/ttf','/trail.css':'text/css','/trail.js':'text/javascript'}
            self.send_response(200)
            self.send_header('Content-Type',mime[self.path])
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
            self.wfile.write(Path(self.path[1:]).read_bytes())
            return
        if not self.authorized() or self.path != '/':
            return self.reply(404,{})
        self.reply(200,Path('index.html').read_bytes(),self.server.store.session(self.cookie()),True)

    def relay(self):
        if not hasattr(self.server, 'relay'):
            self.server.relay = realtime.RelayManager()
        return self.server.relay

    def do_POST(self):
        live_paths = ('/live/start', '/live/append', '/live/poll', '/live/stop')
        is_live_path = self.path in live_paths
        expected_mime = ('audio/wav' if self.path=='/listen'
                         else 'application/octet-stream' if self.path=='/live/append'
                         else 'application/json')
        if ((self.path not in ('/api','/voice','/listen') and not is_live_path) or not self.authorized()
                or self.headers.get_all('Origin') != [('https://' if self.secure() else 'http://')+self.host()]
                or self.headers.get_all('X-Recall') != ['v2']
                or self.headers.get_content_type() != expected_mime):
            return self.reply(403,{'error':'Use the local app.'})
        try:
            size=int(self.headers['Content-Length'])
            require(len(self.headers.get_all('Content-Length'))==1 and not self.headers.get('Transfer-Encoding'))
            live = self.secure() or not hasattr(self.server,'owner')
            if is_live_path:
                require(live)
                self.connection.settimeout(10)
                if self.path=='/live/append':
                    consents = self.headers.get_all('X-Voice-Consent') or []
                    consent = consents[0] if len(consents)==1 else None
                    if consent not in realtime.ALLOWED_CONSENT_HEADERS:
                        raise PermissionError('Explicit consent required.')
                    stream_ids = self.headers.get_all('X-Stream-Id') or []
                    seqs = self.headers.get_all('X-Seq') or []
                    require(len(stream_ids)==1 and len(seqs)==1 and seqs[0].isdigit())
                    require(0<size<=realtime.MAX_CHUNK_BYTES and size%2==0)
                    raw=self.rfile.read(size)
                    require(len(raw)==size)
                    result=self.relay().append(self.cookie(),stream_ids[0],int(seqs[0]),raw,consent)
                else:
                    require(0<size<=4096)
                    data=json.loads(self.rfile.read(size),object_pairs_hook=unique)
                    require(isinstance(data,dict))
                    if self.path=='/live/start':
                        consents = self.headers.get_all('X-Voice-Consent') or []
                        consent = consents[0] if len(consents)==1 else None
                        if consent not in realtime.ALLOWED_CONSENT_HEADERS:
                            raise PermissionError('Explicit consent required.')
                        result=self.relay().start(self.server.store,self.cookie(),data,live,consent)
                    elif self.path=='/live/poll':
                        result=self.relay().poll(self.cookie(),data)
                    else:
                        result=self.relay().stop(self.cookie(),data)
            elif self.path=='/listen':
                consents = self.headers.get_all('X-Voice-Consent') or []
                consent = consents[0] if len(consents)==1 else None
                guardian_ok = self.headers.get_all('X-Guardian-Present') == ['true']
                require(live and 0<size<=voice.MAX_WAV and (consent=='adult-send' or (consent=='guardian-send' and guardian_ok)))
                self.connection.settimeout(10)
                raw=self.rfile.read(size)
                require(len(raw)==size)
                data=dict(action='listen',audio=raw,language=self.headers.get('X-Language'),consent=True)
                result=voice.handle(self.server.store,self.cookie(),data,live)
            else:
                require(0<size<=4096)
                data=json.loads(self.rfile.read(size),object_pairs_hook=unique)
                require(isinstance(data,dict) and data.get('action')!='listen')
                if self.path=='/api':
                    result=self.server.store.call(self.cookie(),data)
                    if result.get('deleted'):
                        self.relay().drop_session(self.cookie())
                else:
                    result=voice.handle(self.server.store,self.cookie(),data,live)
        except PermissionError:
            return self.reply(403,{'error':'Explicit adult or guardian consent is required before live dictation.'})
        except KeyError:
            if is_live_path:
                return self.reply(404,{'error':'Live dictation session ended or expired.'})
            if self.path!='/api':
                return self.reply(400,{'error':'Try probability or grouped mean. Check the exercise count, or type your request.'})
            return self.reply(400,{'error':'Check your answer or preference. Reload if the session or preview changed.'})
        except OverflowError as exc:
            msg = str(exc) if is_live_path and str(exc) else 'Speech limit reached. Keep studying by text.'
            return self.reply(429,{'error':msg})
        except TimeoutError:
            return self.reply(504,{'error':'Sarvam timed out. Try a local clue or retry later.'})
        except RuntimeError:
            return self.reply(503,{'error':'Live dictation is unavailable here. Type or use batch recording.'})
        except (TypeError,ValueError,RecursionError):
            if self.path!='/api':
                return self.reply(400,{'error':'Try a supported Class 10 or Class 12 chapter, or check the exercise count.'})
            return self.reply(400,{'error':'Check your answer or preference. Reload if the session or preview changed.'})
        except Exception:
            return self.reply(502,{'error':'Service unavailable. Live requests never fall back to mock.'})
        self.reply(200,result,'' if result.get('deleted') else None)


if __name__=='__main__':
    os.umask(0o077)
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    server.store=Memory('class10.sqlite')
    server.relay=realtime.RelayManager()
    try:
        server.serve_forever()
    finally:
        server.relay.shutdown()
