"""Local Recall practice server. Run from repository root."""
import json, os, urllib.request
from pathlib import Path
from server import Handler, ThreadingHTTPServer, PORT, Memory
from memory import MODEL, URL
HINTS = ['Compare the two faces of a fair coin.', 'List the four ordered outcomes of two fair tosses.', 'Find die faces strictly greater than four.', 'Count beads by colour, then count all beads.', 'Identify multiples of three from one to eight.']
class Trail(Handler):
    def do_GET(self):
        if self.path == '/trail' and self.valid_host():
            return self.reply(200, Path('Recall.html').read_bytes(), 'text/html')
        super().do_GET()
    def do_POST(self):
        if self.path != '/hint':
            return super().do_POST()
        try:
            if not (self.valid_host() and self.headers.get('Origin') == 'http://' + self.headers['Host'] and self.headers.get_content_type() == 'application/json' and 0 < int(self.headers['Content-Length']) <= 128):
                raise ValueError()
            i = json.loads(self.rfile.read(int(self.headers['Content-Length'])))['id']
            if type(i) is not int or not 0 <= i < len(HINTS):
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            return self.reply(400,b'{}')
        try:
            body = dict(model=MODEL, max_tokens=120, messages=[dict(role='system', content='Coach a Class 10 NCERT learner in friendly Hinglish. Ask one short guiding question based on this hint. Do not reveal the answer or add links.'),dict(role='user',content=HINTS[i])])
            req = urllib.request.Request(URL,json.dumps(body).encode(),{'Content-Type':'application/json','api-subscription-key':os.environ['SARVAM_API_KEY']})
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,*args):
                    return None
            with urllib.request.build_opener(NoRedirect()).open(req,timeout=15) as res:
                hint=json.load(res)['choices'][0]['message']['content']
            if not isinstance(hint,str) or not 0 < len(hint.strip()) <= 350:
                raise ValueError()
            self.reply(200,json.dumps({'hint':hint}).encode())
        except Exception:
            self.reply(502,b'{}')
if __name__ == '__main__':
    app=ThreadingHTTPServer(('127.0.0.1',PORT),Trail)
    app.store=Memory('memory.sqlite')
    app.serve_forever()
