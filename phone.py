"""Private, mock-only Serve backend. Never expose this listener externally."""
import json
import os
import subprocess
from server import Handler, ThreadingHTTPServer, Memory, PORT


def identity():
    status = json.loads(subprocess.check_output(['/usr/bin/tailscale','status','--json'],timeout=5))
    node = status['Self']
    if status['BackendState'] != 'Running' or node.get('Tags'):
        raise RuntimeError('Tailnet identity unavailable')
    owner = status['User'][str(node['UserID'])]['LoginName']
    if not owner or not owner.isascii():
        raise RuntimeError('Invalid owner')
    hostname = node['DNSName'].rstrip('.')
    if not hostname.endswith('.ts.net'):
        raise RuntimeError('Unexpected Serve host')
    return owner, f'{hostname}:{PORT}'


if __name__ == '__main__':
    os.umask(0o077)
    secure = os.getenv('RECALL_HTTPS')=='1'
    if not secure:
        os.environ.pop('SARVAM_API_KEY',None)
    server = ThreadingHTTPServer(('127.0.0.1',18768 if secure else 18766),Handler)
    server.owner, server.public_host = identity()
    server.tls_proxy = secure
    if secure:
        server.public_host = server.public_host.split(':')[0]
    server.store = Memory('phone.sqlite')
    server.serve_forever()
