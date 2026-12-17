"""Exercise the packaged binary and its browser protocol with an offline subscription."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

from websockets.sync.client import connect
from websockets.exceptions import InvalidStatus


class Subscription(BaseHTTPRequestHandler):
    content = b"""
mixed-port: 1
allow-lan: true
proxies:
  - {name: first, type: socks5, server: 127.0.0.1, port: 9020}
  - {name: second, type: socks5, server: 127.0.0.1, port: 9021}
"""

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.content)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def service(data):
    env = dict(os.environ, FUNCLASH_DATA=str(data), FUNCLASH_LISTEN=host,
               FUNCLASH_PANEL_ORIGINS="https://panel.example", FUNCLASH_PROXY_PORT=str(proxy))
    process = subprocess.Popen([sys.argv[1]], env=env)
    try:
        for attempt in range(100):
            assert process.poll() is None
            try:
                with urlopen(origin, timeout=2) as response:
                    assert response.read()
                break
            except OSError:
                time.sleep(0.05)
        token = (data / "panel.token").read_text().strip()
        with connect(bridge, origin=origin) as ws:
            ws.send(json.dumps({"hello": {"protocol": 2, "token": token}}))
            welcome = json.loads(ws.recv(5))["welcome"]
            yield ws, welcome["config"]["service"]
    finally:
        process.terminate()
        process.wait(timeout=5)


def receive(ws, key):
    while True:
        payload = json.loads(ws.recv(10))["p"]
        if key in payload:
            return payload


def call(method, args=None, failure=False):
    ws.send(json.dumps({"c": "core", "p": {"id": "1", "method": method, "arguments": args}}))
    reply = receive(ws, "id")
    assert ("error" in reply) == failure, reply
    return reply.get("result")


host = f"127.0.0.1:{free_port()}"
proxy = free_port()
origin = f"http://{host}"
bridge = f"ws://{host}/bridge"
with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Subscription) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    data = Path(tmp)
    with service(data) as (ws, state):
        assert state["profiles"] == []
        try:
            with connect(bridge, origin="http://other.invalid"):
                raise AssertionError("cross-origin connection accepted")
        except InvalidStatus as error:
            assert error.response.status_code == 403
        with connect(bridge, origin="https://panel.example") as other:
            other.send(json.dumps({"hello": {"protocol": 2, "token": "bad"}}))
            assert json.loads(other.recv(5))["reject"]["reason"] == "badToken"
        call("shutdown", failure=True)
        url = f"http://127.0.0.1:{server.server_port}/sub"
        call("panel.importSubscription", {"url": url, "label": "sample"})
        state = receive(ws, "service")["service"]
        assert url not in json.dumps(state)
        profile = state["active"]
        call("panel.setRunning", True)
        with socket.create_connection(("127.0.0.1", proxy), timeout=3):
            pass
        call("panel.selectProxy", {"profileId": profile, "group": "Proxy", "proxy": "second"})
        Subscription.content = b"invalid"
        call("panel.updateSubscription", profile, failure=True)
        assert call("getProxies")["proxies"]["Proxy"]["now"] == "second"
        ws.send(json.dumps({"c": "core", "p": {"watchTraffic": True}}))
        assert "total" in receive(ws, "traffic")["traffic"]
    with service(data) as (ws, restored):
        assert restored["active"] == profile and restored["startedAt"]
        assert call("getProxies")["proxies"]["Proxy"]["now"] == "second"
        call("panel.setRunning", False)
        assert call("panel.getStartTime") is None
        call("panel.setRunning", True)
        call("panel.deleteSubscription", profile)
        assert call("panel.getStartTime") is None
    server.shutdown()
