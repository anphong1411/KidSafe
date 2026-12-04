"""Authenticated loopback IPC; a tray lease expires five seconds after icon loss.

This token-based prototype is NOT an anti-spoofing proof against another process
running as the same user. The installed ACL/PID/session checks require lab review.
"""
from __future__ import annotations

import hmac
import inspect
import json
import threading
from agent.storage import QueueFull
from agent.transport import HTTPFailure
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class TrayIPC:
    def __init__(self, token, status, lease, request_time, *, port=17843, verify_peer=None, lease_status=None, submit_task=None):
        if len(token) < 32:
            raise ValueError("IPC token needs at least 32 characters")
        verify_peer = verify_peer or (lambda payload, address: False)
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def _handle(self):
                if self.client_address[0] != "127.0.0.1" or not hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + token):
                    self.send_error(403)
                    return
                if self.headers.get("Origin"):
                    self.send_error(403)
                    return
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 <= size <= 4096:
                    self.send_error(413)
                    return
                payload = json.loads(self.rfile.read(size) or b"{}")
                if not isinstance(payload, dict):
                    raise ValueError('Expected an IPC object')
                if not verify_peer(payload, self.client_address):
                    self.send_error(403)
                    return
                if self.command == "POST" and self.path == "/lease":
                    if payload.get("icon_visible") is not True:
                        self.send_error(403)
                        return
                    lease(payload)
                    result = (lease_status or status)()
                elif self.command == "POST" and self.path == "/request-time":
                    minutes = payload.get('minutes', 15)
                    kind = payload.get('kind', 'more_time')
                    if type(minutes) is not int or not 1 <= minutes <= 1440 or kind not in ('more_time', 'entertainment_time'):
                        self.send_error(400)
                        return
                    if len(inspect.signature(request_time).parameters) >= 3:
                        result = request_time(minutes, payload.get('message', ''), kind)
                    else:
                        result = request_time(minutes, payload.get('message', ''))
                elif self.command == "POST" and self.path == "/submit-task":
                    if submit_task is None:
                        self.send_error(404)
                        return
                    task_id = payload.get('task_id')
                    note = payload.get('note', '')
                    if (not isinstance(task_id, str) or not 1 <= len(task_id) <= 128
                            or any(ch in task_id for ch in '/\\?# \t\r\n')
                            or not isinstance(note, str) or len(note) > 200 or any(ord(ch) < 32 for ch in note)):
                        self.send_error(400)
                        return
                    result = submit_task(task_id, note)
                elif self.command == "GET" and self.path == "/status":
                    result = status()
                else:
                    self.send_error(404)
                    return
                data = json.dumps(result).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            def do_GET(self):
                try:
                    self._handle()
                except (ValueError, TypeError):
                    self.send_error(400)
                except QueueFull:
                    self.send_error(503)
                except HTTPFailure as error:
                    self.send_error(error.status if 400 <= error.status < 600 else 502)
                except OSError:
                    self.send_error(503)
            do_POST = do_GET
        self.server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.server.daemon_threads = True
        self.thread = None
    def start(self):
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        if self.thread:
            self.thread.join(2)
