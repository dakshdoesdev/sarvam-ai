import json
import os
import secrets
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

from memory import Memory, MODEL, extract, require, unique

PORT = 8765
pending = {}
lock = Lock()


def mode():
    return MODEL if os.getenv('SARVAM_API_KEY') else 'Offline mock'


def handle(db, data):
    user, action = data['user'], data['action']
    rows = db.history(user)
    if action == 'preview':
        text = data['text']
        proposal = extract(text)
        token = secrets.token_urlsafe(24)
        with lock:
            pending[user] = (token, time.monotonic(), len(rows), proposal['level'], text)
        return dict(token=token, **proposal)
    if action == 'confirm':
        with lock:
            token, start, version, level, text = pending[user]
            require(token == data['token'] and time.monotonic() - start < 300)
            del pending[user]
        db.change(user, version, action, level, mode(), text)
    elif action in ('undo', 'revoke'):
        db.change(user, data['version'], action)
    else:
        require(action == 'state')
    rows = db.history(user)
    return dict(history=rows, current=rows[0]['level'] if rows else None, mode=mode())


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def valid_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{PORT}', f'localhost:{PORT}')

    def do_GET(self):
        if not self.valid_host() or self.path != '/':
            return self.reply(404, b'{}')
        self.reply(200, Path('index.html').read_bytes(), 'text/html')

    def do_POST(self):
        try:
            require(self.valid_host() and self.path == '/api')
            origin = self.headers.get('Origin')
            require(not origin or origin == 'http://' + self.headers['Host'])
            require(self.headers.get_content_type() == 'application/json')
            size = int(self.headers['Content-Length'])
            require(0 < size <= 4096)
            data = json.loads(self.rfile.read(size), object_pairs_hook=unique)
            result = handle(self.server.store, data)
        except (KeyError, TypeError, ValueError):
            return self.reply(400, b'{"error":"Invalid preference or stale preview. Refresh and try a sample."}')
        except Exception:
            return self.reply(502, b'{"error":"Service unavailable. No mock fallback. Try again."}')
        self.reply(200, json.dumps(result).encode())


if __name__ == '__main__':
    httpd = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    httpd.store = Memory('memory.sqlite')
    httpd.serve_forever()
