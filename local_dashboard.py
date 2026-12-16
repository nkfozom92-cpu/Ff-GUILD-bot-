"""Read-only, loopback-only diagnostic dashboard. No game network requests."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOST, PORT = '127.0.0.1', 20000


def status():
    errors = []
    def read(name, expected, default):
        try:
            data = json.loads((ROOT / name).read_text(encoding='utf-8'))
            if not isinstance(data, expected):
                raise ValueError('unexpected JSON structure')
            return data
        except (OSError, ValueError) as exc:
            errors.append(f'{name}: {exc.__class__.__name__}')
            return default
    accounts = read('accounts.json', list, [])
    glory = read('glory.json', dict, {})
    teams = list((ROOT / 'teams').glob('group_*.json'))
    value = glory.get('glory', 0)
    return {'saved_accounts': len(accounts), 'saved_teams': len(teams),
            'saved_glory': value if isinstance(value, int) else 0,
            'mode': 'Local diagnostics only', 'errors': errors}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Reject non-local Host headers to limit DNS-rebinding access.
        if self.headers.get('Host') not in (f'{HOST}:{PORT}', f'localhost:{PORT}', HOST, 'localhost'):
            self.send_error(403)
            return
        if self.path in ('/', '/dashboard', '/index'):
            try:
                body = (ROOT / 'templates' / 'local_dashboard.html').read_bytes()
            except OSError:
                self.send_error(500, 'Diagnostic template missing')
                return
            kind = 'text/html; charset=utf-8'
        elif self.path == '/api/status':
            body = json.dumps(status()).encode('utf-8')
            kind = 'application/json; charset=utf-8'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)


def run():
    try:
        with ThreadingHTTPServer((HOST, PORT), Handler) as server:
            print(f'Local diagnostic dashboard: http://{HOST}:{PORT}', flush=True)
            print('Read-only mode. No game connections. Ctrl+C to stop.', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    except OSError as exc:
        raise SystemExit(f'Cannot start dashboard on port {PORT}: {exc}') from exc


if __name__ == '__main__':
    run()
