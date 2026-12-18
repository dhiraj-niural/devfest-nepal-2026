"""Run python3 server.py. Use --student to connect your answer key."""
import io
import json
import sys
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import urlparse
import model
import combined
from rules import evaluate, winner
from package import bundle

ADDRESS = ('127.0.0.1', 8791)
HOST = '%s:%s' % ADDRESS
busy = Lock()
student = '--student' in sys.argv


def student_key(routes, offline, guess):
    # Reload only the student's own local file when the page is refreshed.
    import challenge
    from importlib import reload
    return reload(challenge).choose(routes, offline, guess)


class Handler(BaseHTTPRequestHandler):
    def output(self, code, mime, body):
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; font-src data:; media-src data: blob:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') != HOST or self.path != '/':
            return self.send_error(404)
        try:
            page = bundle(True, student_key if student else None)
        except Exception as exc:
            return self.output(500,'text/plain',str(exc).encode())
        self.output(200, 'text/html; charset=utf-8', page)

    def do_POST(self):
        if self.headers.get('Host') != HOST or self.headers.get('Origin') != 'http://'+HOST:
            return self.send_error(403)
        parts = urlparse(self.path).path.split('/')
        joint = len(parts) == 5 and parts[1] == 'combined' and parts[4] in combined.PROMPTS
        if (not (joint or (len(parts) == 4 and parts[1] == 'run')) or parts[2] not in model.MODELS
                or parts[3] not in ['0','1','2','mic']):
            return self.send_error(404)
        if not busy.acquire(False):
            return self.send_error(409)
        streaming = not joint and self.headers.get('Accept') == 'application/x-ndjson'
        def emit(**event):
            self.wfile.write(json.dumps(event).encode() + b'\n')
            self.wfile.flush()
        if streaming:
            self.send_response(200)
            self.send_header('Content-Type', 'application/x-ndjson')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Connection', 'close')
            self.end_headers()
            self.close_connection = True
        try:
            n = None if parts[3] == 'mic' else int(parts[3])
            if n is None:
                length = int(self.headers.get('Content-Length','0'))
                if not 44 < length <= 500000:
                    raise ValueError('Record up to 12 seconds.')
                wav = self.rfile.read(length)
                with wave.open(io.BytesIO(wav)) as reader:
                    if (reader.getnchannels(),reader.getsampwidth(),reader.getframerate()) != (1,2,16000):
                        raise ValueError('Expected mono 16 kHz WAV.')
                    if reader.getnframes() > 192000:
                        raise ValueError('Record up to 12 seconds.')
            else:
                wav = (model.ASSETS/f'note{n}.wav').read_bytes()
            if joint:
                trace = combined.run(parts[2], wav, (model.ASSETS/'board.png').read_bytes(), parts[4])
                self.output(200, 'application/json', json.dumps(trace).encode())
                return
            def report(stage, value, ms):
                emit(stage=stage, value=value, ms=ms)
            trace = model.run(parts[2], wav, (model.ASSETS/'board.png').read_bytes(),
                              completed=report if streaming else None)
            result = evaluate(trace,n,student_key if student else winner)
            if streaming:
                emit(result=result)
            else:
                self.output(200,'application/json',json.dumps(result).encode())
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            if streaming:
                emit(error=str(exc)[:220])
            else:
                self.output(422,'application/json',json.dumps({'error':str(exc)[:220]}).encode())
        finally:
            busy.release()


if __name__ == '__main__':
    print('Open http://'+HOST, flush=True)
    ThreadingHTTPServer(ADDRESS,Handler).serve_forever()
