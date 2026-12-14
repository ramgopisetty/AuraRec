#!/usr/bin/env python3
"""Lightweight authenticated localhost proxy to the IAM-protected Cloud Run AuraRec app.

Usage:
  .venv/bin/python scripts/local_proxy.py            # serves http://127.0.0.1:8080
  .venv/bin/python scripts/local_proxy.py 8085       # custom port

Then open:
  http://127.0.0.1:8080/lookbook   (Instant Precomputed Top-100 Lookbook & Virtual Try-On)
  http://127.0.0.1:8080/           (Real-Time 4-Tab AlloyDB Express AI Studio)
  http://127.0.0.1:8080/docs       (OpenAPI / Swagger)
"""
from __future__ import annotations

import http.server
import socketserver
import subprocess
import sys
import threading
import time
import httpx

TARGET = "https://aurarec-api-815285974600.us-west1.run.app"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
GCLOUD_CFG = "default"

_tok_lock = threading.Lock()
_tok_val = ""
_tok_exp = 0.0
_client = httpx.Client(timeout=120.0, follow_redirects=False)


def get_id_token() -> str:
    global _tok_val, _tok_exp
    now = time.time()
    if _tok_val and now < _tok_exp:
        return _tok_val
    with _tok_lock:
        if _tok_val and time.time() < _tok_exp:
            return _tok_val
        _tok_val = subprocess.check_output(
            ["gcloud", f"--configuration={GCLOUD_CFG}", "-q", "auth", "print-identity-token"],
            text=True,
        ).strip()
        _tok_exp = time.time() + 2700  # refresh every 45 min
        return _tok_val


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def _forward(self, method: str) -> None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length > 0 else None
        hdrs = {"Authorization": f"Bearer {get_id_token()}"}
        for k in ("Content-Type", "Accept"):
            if self.headers.get(k):
                hdrs[k] = self.headers[k]
        resp = _client.request(method, TARGET + self.path, headers=hdrs, content=body)
        self.send_response(resp.status_code)
        skip = {"transfer-encoding", "content-encoding", "connection", "content-length"}
        for k, v in resp.headers.items():
            if k.lower() not in skip:
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(resp.content)))
        self.end_headers()
        if method != "HEAD":
            self.wfile.write(resp.content)

    def do_GET(self): self._forward("GET")
    def do_POST(self): self._forward("POST")
    def do_PUT(self): self._forward("PUT")
    def do_DELETE(self): self._forward("DELETE")
    def do_HEAD(self): self._forward("HEAD")
    def log_message(self, fmt, *args): pass


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    get_id_token()
    print(f"AuraRec Live Cloud Run Proxy -> {TARGET}", flush=True)
    print(f"  For You (Minimal Persona) : http://127.0.0.1:{PORT}/for-you", flush=True)
    print(f"  Instant Lookbook & Try-On : http://127.0.0.1:{PORT}/lookbook", flush=True)
    print(f"  Real-Time Demo Studio     : http://127.0.0.1:{PORT}/", flush=True)
    print(f"  OpenAPI / Swagger         : http://127.0.0.1:{PORT}/docs", flush=True)
    with ThreadedServer(("127.0.0.1", PORT), ProxyHandler) as srv:
        srv.serve_forever()
