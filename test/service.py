"""Exercise the packaged binary and its browser protocol with an offline subscription."""

import base64
import hashlib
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
from urllib.error import HTTPError
from urllib.request import urlopen

from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed, InvalidStatus
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305


def backup(entries):
    nonce, salt = os.urandom(12), os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", dav["passphrase"].encode(), salt, 600000)
    plain = json.dumps({"version": 2, "subscriptions": entries}).encode()
    return ChaCha20Poly1305(key).encrypt(nonce, plain, b"FunClash subscriptions v2") + nonce + salt


class Subscription(BaseHTTPRequestHandler):
    folder = "/private/FunClash/"
    manifest = folder + "subscriptions-v2.enc"
    content = b"""
mixed-port: 1
allow-lan: true
proxies:
  - {name: first, type: socks5, server: 127.0.0.1, port: 9020}
  - {name: second, type: socks5, server: 127.0.0.1, port: 9021}
  - {name: both, type: hysteria2, server: example.org, port: 443, password: demo, udp: true, mport: ignored, ports: "10000-10005"}
  - {name: alias, type: hysteria2, server: example.org, password: demo, mport: "10000-10005"}
"""

    def respond(self, code, body=b""):
        self.send_response(code)
        if self.path.startswith("/sub"):
            self.send_header("Subscription-Userinfo","upload=123; download=456; total=1000; custom=999")
        self.end_headers()
        self.wfile.write(body)

    def authorize(self):
        auth = self.headers.get("Authorization", "")
        if self.server.digest:
            if auth.startswith("Digest ") and f'uri="{self.path}"' in auth:
                return True
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Digest realm="dav", nonce="12345", qop="auth"')
            self.end_headers()
        elif auth == "Basic " + base64.b64encode(b"reader:dav-secret").decode():
            return True
        else:
            self.respond(401)
        return False

    def do_GET(self):
        if self.path.startswith("/sub"):
            assert not self.headers.get("Authorization")
            return self.respond(200, self.content)
        if self.path.startswith("/redirect/"):
            self.send_response(302)
            self.send_header("Location", self.manifest)
            self.end_headers()
            return
        if self.authorize():
            assert self.path == self.manifest
            if self.server.hold:
                self.server.waiting.set()
                assert self.server.resume.wait(8)
            if self.server.file is None:
                return self.respond(404)
            self.respond(200, self.server.file)

    def do_MKCOL(self):
        if self.authorize():
            assert self.path == self.folder
            self.respond(201 if self.server.file is None else 405)

    def do_PUT(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.authorize():
            assert self.path == self.manifest
            self.server.file = body
            self.respond(204)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def service(data, binary=sys.argv[1]):
    env = dict(os.environ, FUNCLASH_DATA=str(data), FUNCLASH_LISTEN=host,
               FUNCLASH_PANEL_ORIGINS="https://panel.example", FUNCLASH_PROXY_PORT=str(proxy))
    process = subprocess.Popen([binary, "api"], env=env)
    try:
        for attempt in range(100):
            assert process.poll() is None
            try:
                with urlopen(origin, timeout=2):
                    raise AssertionError("API-only mode served a web page")
            except HTTPError as error:
                assert error.code == 404
                break
            except OSError:
                time.sleep(0.05)
        else:
            raise AssertionError("API did not start")
        token = (data / "owner.token").read_text().strip()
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
    server.digest = False
    server.hold = False
    server.file = None
    sample = Subscription.content
    dav = {"uri": f"http://127.0.0.1:{server.server_port}/private", "user": "reader",
           "password": "dav-secret", "passphrase": "independent-backup-password"}
    data = Path(tmp) / "first"
    data.mkdir()
    key_file = Path(tmp) / "service.key"
    key_file.write_bytes(os.urandom(32))
    key_file.chmod(0o600)
    os.environ["FUNCLASH_KEY_FILE"] = str(key_file)
    (data / "profiles.json").write_text(json.dumps({
        "profiles": [], "mode": "direct", "active": None, "running": False, "webdav": None
    }))
    with service(data, sys.argv[-1]) as (ws, state):
        assert state["profiles"] == [] and state["mode"] == "direct"
        with connect(bridge, origin=origin) as legacy:
            legacy.send(json.dumps({"hello": {"protocol": 1, "token": "unused"}}))
            assert json.loads(legacy.recv(5))["reject"]["reason"] == "protocolMismatch"
        assert not (data / "profiles.json").exists()
        assert (data / "profiles.enc").stat().st_mode & 0o077 == 0
        one = call("panel.pair", "phone")
        two = call("panel.pair", "tablet")
        call("panel.pair", "phone", failure=True)
        devices = call("panel.devices")
        assert [d["name"] for d in devices] == ["phone", "tablet"]
        assert one != two and one not in (data / "devices.json").read_text()
        with connect(bridge, origin=origin) as first, connect(bridge, origin=origin) as other:
            for peer, secret in [(first, one), (other, two)]:
                peer.send(json.dumps({"hello": {"protocol": 2, "token": secret}}))
                assert not json.loads(peer.recv(5))["welcome"]["config"]["owner"]
                peer.send(json.dumps({"c": "core", "p": {"id": "d", "method": "panel.devices"}}))
                denied = receive(peer, "id")
                assert denied["id"] == "d" and denied["result"] is None
                assert denied["error"]["code"] == "permission_denied"
            call("panel.revoke", devices[0]["id"])
            try:
                first.recv(5)
                raise AssertionError("Revoked connection stayed open")
            except ConnectionClosed:
                pass
            other.send(json.dumps({"c": "core", "p": {"id": "a", "method": "panel.getStartTime"}}))
            assert receive(other, "id") == {"id": "a", "result": None}
        with connect(bridge, origin=origin) as again:
            again.send(json.dumps({"hello": {"protocol": 2, "token": one}}))
            assert json.loads(again.recv(5))["reject"]["reason"] == "badToken"
        call("panel.setMode", "rule")
        receive(ws, "service")
        assert call("getProxies") == {"proxies": {}, "all": []}
        empty = call("getProxies", {"compact": True})
        assert call("getProxies", {"compact": True, "revision": empty["revision"],
                                   "selectionRevision": empty["selectionRevision"]})["unchanged"]
        call("panel.setRunning", True, failure=True)
        assert state["webDav"] == {"configured": False}
        call("panel.setWebDav", {**dav, "password": "wrong"}, failure=True)
        call("panel.setWebDav", {**dav, "uri": "http://example.com/"}, failure=True)
        call("panel.setWebDav", {**dav, "uri": dav["uri"].replace("private", "redirect")}, failure=True)
        call("panel.setWebDav", dav)
        assert receive(ws, "service")["service"]["webDav"] == {
            "configured": True, "auto": False, "failed": False, "lastSync": None}
        call("panel.backupSubscriptions", failure=True)
        assert server.file is None
        try:
            with connect(bridge, origin="http://other.invalid"):
                raise AssertionError("cross-origin connection accepted")
        except InvalidStatus as error:
            assert error.response.status_code == 403
        with connect(bridge, origin="https://panel.example") as other:
            other.send(json.dumps({"hello": {"protocol": 2, "token": "bad"}}))
            assert json.loads(other.recv(5))["reject"]["reason"] == "badToken"
        call("shutdown", failure=True)
        ws.send(json.dumps({"c": "core", "p": {"id": "blocked", "method": "secret-injected"}}))
        reply = receive(ws, "id")
        assert reply["error"]["code"] == "not_implemented" and "secret-injected" not in str(reply)
        url = f"http://127.0.0.1:{server.server_port}/sub"
        call("panel.importSubscription", {"url": url, "label": "sample"})
        state = receive(ws, "service")["service"]
        assert url not in json.dumps(state)
        item = state["profiles"][0]
        quota = {"upload": 123, "download": 456, "total": 1000}
        if len(sys.argv) == 2:
            at = item["updated"] // 1000
            quota["sample"] = {"at": at, "baseAt": at, "baseUsed": 579}
        assert item["quota"] == quota
        profile = state["active"]
        settings = {"airportUrl": "https://example.org/account", "intervalMinutes": 120, "autoUpdate": False}
        edit = {"id": profile, "label": "edited", "settings": settings}
        for invalid in ({"airportUrl": "javascript:alert(1)"}, {"airportUrl": url}, {"intervalMinutes": 0}):
            call("panel.editSubscription", {**edit, "settings": {**settings, **invalid}}, failure=True)
        call("panel.editSubscription", edit)
        assert receive(ws, "service")["service"]["profiles"][0]["settings"] == settings
        call("panel.updateSubscription", profile)
        updated = receive(ws, "service")["service"]["profiles"][0]
        assert updated["settings"] == settings and updated["label"] == "edited" and url not in json.dumps(updated)
        Subscription.content = b"invalid"
        call("panel.editSubscription", {**edit, "url": url + "-new"}, failure=True)
        Subscription.content = sample
        assert call("panel.activity", "live") == []
        call("panel.delays", {"profileId": profile, "nodes": ["bad"] * 7}, failure=True)
        assert call("panel.delays", {"profileId": profile, "nodes": ["absent"]}) == {"absent": None}
        available = call("getProxies")
        assert "Proxy" in available["all"] and "GLOBAL" in available["all"]
        assert available["proxies"]["Proxy"]["all"] == ["first", "second", "both", "alias"]
        with socket.socket() as occupied:
            occupied.bind(("127.0.0.1", proxy))
            occupied.listen()
            call("panel.setRunning", True, failure=True)
            assert call("panel.getStartTime") is None
        call("panel.setRunning", True)
        with socket.create_connection(("127.0.0.1", proxy), timeout=3):
            pass
        call("panel.selectProxy", {"profileId": profile, "group": "Proxy", "proxy": "second"})
        call("panel.selectProxy", {"profileId": profile, "group": "Proxy", "proxy": "missing"}, failure=True)
        call("panel.applyProfile")
        call("panel.setMode", "global")
        call("panel.setMode", "rule")
        assert call("getProxies")["proxies"]["Proxy"]["now"] == "second"
        assert call("panel.getStartTime")
        with socket.create_connection(("127.0.0.1", proxy), timeout=3):
            pass
        assert call("panel.backupSubscriptions") == 1
        for secret in (url, dav["password"], dav["passphrase"]):
            assert secret.encode() not in server.file
            assert secret.encode() not in (data / "profiles.enc").read_bytes()
        call("panel.setWebDav", {**dav, "passphrase": "other-incorrect-passphrase"}, failure=True)
        original = server.file
        server.digest = True
        assert call("panel.backupSubscriptions") == 1
        server.digest = False
        assert original != server.file
        Subscription.content = b"invalid"
        call("panel.updateSubscription", profile, failure=True)
        assert call("getProxies")["proxies"]["Proxy"]["now"] == "second"
        ws.send(json.dumps({"c": "core", "p": {"watchTraffic": True}}))
        stats = receive(ws, "traffic")["traffic"]
        assert all(isinstance(stats[k], int) for k in ("live","requests","dns"))
        ws.send(json.dumps({"c": "core", "p": {"watchTraffic": False}}))
        for flag in [False, True]:
            snapshot = call("getTrafficSnapshot", flag)
            assert snapshot["total"] == call("getTotalTraffic", flag)
            assert call("getTotalTraffic", {"history": flag})
        call("getTotalTraffic", {"history": "invalid"}, failure=True)
        for view in ("live", "requests", "dns"):
            assert isinstance(call("panel.activity", view), list)
        call("panel.activity", "unknown", failure=True)
        for kind in ("rate", "total"):
            assert all(isinstance(stats[kind][field], int) for field in ("up", "down"))
    with service(data) as (ws, restored):
        assert call("panel.devices") == devices[1:]
        with connect(bridge, origin=origin) as paired:
            paired.send(json.dumps({"hello": {"protocol": 2, "token": two}}))
            assert not json.loads(paired.recv(5))["welcome"]["config"]["owner"]
        assert restored["profiles"][0]["settings"] == settings
        assert restored["active"] == profile and restored["startedAt"]
        assert call("getProxies")["proxies"]["Proxy"]["now"] == "second"
        call("panel.setRunning", False)
        assert call("panel.getStartTime") is None
        call("panel.setRunning", True)
        call("panel.deleteSubscription", profile)
        assert call("panel.getStartTime") is None
        assert call("getProxies") == {"proxies": {}, "all": []}
    Subscription.content = sample
    second = data / "second"
    with service(second) as (ws, state):
        call("panel.setWebDav", dav)
        call("panel.backupSubscriptions", failure=True)
        assert call("panel.restoreSubscriptions") == 1
        state = receive(ws, "service")["service"]
        assert state["active"] and not state["startedAt"] and state["profiles"][0]["picks"] == {}
        assert state["webDav"]["lastSync"]
        assert state["profiles"][0]["settings"] == settings
        assert url not in json.dumps(state) and dav["password"] not in json.dumps(state)
        server.waiting = threading.Event()
        server.resume = threading.Event()
        server.hold = True
        ws.send(json.dumps({"c": "core", "p": {"id": "pull", "method": "panel.restoreSubscriptions"}}))
        assert server.waiting.wait(5)
        ws.send(json.dumps({"c": "core", "p": {"id": "next", "method": "panel.getStartTime"}}))
        assert ws.ping().wait(3), "WebDAV fetch blocked the WebSocket heartbeat"
        server.hold = False
        server.resume.set()
        assert receive(ws, "id") == {"id": "pull", "result": 0}
        assert receive(ws, "id") == {"id": "next", "result": None}
        active = state["active"]
        call("panel.selectProxy", {"profileId": active, "group": "Proxy", "proxy": "second"})
        call("panel.setMode", "global")
        call("panel.setRunning", True)
        before = receive(ws, "service")["service"]
        extra = {"label": "more", "url": url + "-2"}
        server.file = backup([extra, {"label": "bad", "url": "file:///invalid"}])
        call("panel.restoreSubscriptions", failure=True)
        failed = receive(ws, "service")["service"]
        assert failed["webDav"]["failed"] and failed["profiles"] == before["profiles"]
        for invalid in (bytes([original[0] ^ 1]) + original[1:], b"PK", b'{"version":2,"subscriptions":[]}', b"x" * (2**21 + 1)):
            server.file = invalid
            call("panel.restoreSubscriptions", failure=True)
        server.file = backup([extra, extra])
        assert call("panel.restoreSubscriptions") == 1
        merged = receive(ws, "service")["service"]
        assert merged["profiles"][0] == before["profiles"][0] and len(merged["profiles"]) == 2
        assert merged["startedAt"] == before["startedAt"] and merged["mode"] == "global"
        assert not merged["webDav"]["failed"] and merged["active"] == active
        call("panel.setWebDavAuto", True)
        server.file = backup([{"label": "auto", "url": url + "-3"}])
    with service(second) as (ws, state):
        if len(state["profiles"]) == 2:
            state = receive(ws, "service")["service"]
        assert state["webDav"]["auto"] and state["profiles"][-1]["label"] == "auto"
        assert state["active"] == active and state["startedAt"]
        call("panel.setWebDav")
        assert receive(ws, "service")["service"]["webDav"] == {"configured": False}
        assert dav["password"].encode() not in (second / "profiles.enc").read_bytes()
        call("panel.restoreSubscriptions", failure=True)
    encrypted = (second / "profiles.enc").read_bytes()
    for permissions in (0o644, 0o600):
        key_file.write_bytes(os.urandom(32))
        key_file.chmod(permissions)
        failed = subprocess.run([sys.argv[1], "api"], timeout=5, capture_output=True,
                                env=dict(os.environ, FUNCLASH_DATA=str(second)))
        assert failed.returncode != 0
        assert (second / "profiles.enc").read_bytes() == encrypted
        assert dav["password"].encode() not in failed.stderr
    server.shutdown()
