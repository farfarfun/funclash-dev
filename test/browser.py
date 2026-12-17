"""Launch the packaged Flutter app and verify the browser subscribes to the Rust host."""
import base64
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
import os
from pathlib import Path
import subprocess
import tempfile
import time

from playwright.sync_api import sync_playwright
from websockets.sync.client import connect


class MixedSubscription(BaseHTTPRequestHandler):
    def do_GET(self):
        proxies = []
        for index in range(47):
            node = {"name": f"demo-{index}", "server": "example.org", "port": 443, "udp": True}
            if index < 34:
                node.update(type="vless", uuid="a7092636-1c9f-46b4-abc6-cbc59e8faeb9", tls=True,
                            servername="example.org", **{"client-fingerprint": ["safari", "chrome", "ios"][index % 3]})
                if index < 20:
                    key = base64.urlsafe_b64encode(bytes(range(32))).decode().rstrip("=")
                    node.update(flow="xtls-rprx-vision", **{"reality-opts": {"public-key": key, "short-id": "01020304"}})
                else:
                    node.update(network="ws", flow="", **{"ws-opts": {"path": "/demo", "headers": {"Host": "example.org"}}})
            else:
                node.update(type="hysteria2", password="example", sni="example.org",
                            fingerprint="ab" * 32, **{"skip-cert-verify": True})
                if index < 43:
                    node.update(port=10000, ports="10000-10005", mport="10000-10005")
            proxies.append(node)
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(json.dumps({"proxies": proxies}, ensure_ascii=False).encode())


def check_subscription(token):
    origin = "http://127.0.0.1:8818"
    with HTTPServer(("127.0.0.1", 0), MixedSubscription) as source, connect(
            "ws://127.0.0.1:8818/bridge", origin=origin) as ws:
        Thread(target=source.serve_forever, daemon=True).start()
        ws.send(json.dumps({"hello": {"protocol": 2, "token": token}}))
        assert "welcome" in json.loads(ws.recv(timeout=5))

        def call(method, args=None):
            ws.send(json.dumps({"c": "core", "p": {"method": method, "id": method, "arguments": args}}))
            while True:
                reply = json.loads(ws.recv(timeout=10))["p"]
                if reply.get("id") == method:
                    assert "error" not in reply, reply
                    return reply["result"]

        url = f"http://127.0.0.1:{source.server_port}/subscription?key=demo"
        assert call("panel.importSubscription", {"label": "Demo", "url": url})
        names = call("getProxies")["proxies"]["Proxy"]["all"]
        assert names == [f"demo-{i}" for i in range(47)]
        print("Imported all 47 VLESS Reality, WebSocket and Hysteria2 nodes")
        source.shutdown()


with tempfile.TemporaryDirectory() as home, sync_playwright() as playwright:
    env = dict(os.environ, FUNCLASH_DATA=home, FUNCLASH_LISTEN="127.0.0.1:8818")
    process = subprocess.Popen(["./funclash-cli", "serve"], cwd="bundle", env=env)
    try:
        token_path = Path(home, "owner.token")
        for _ in range(100):
            assert process.poll() is None
            if token_path.exists():
                break
            time.sleep(0.05)
        check_subscription(token_path.read_text().strip())
        browser = playwright.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        watching = []
        errors = []

        def record(payload):
            frame = json.loads(payload)
            if frame.get("p", {}).get("watchTraffic"):
                watching.append(True)
            assert frame.get("c", "core") == "core"

        page.on("websocket", lambda socket: socket.on("framesent", record))
        page.on("pageerror", lambda error: errors.append(error.name))
        page.goto("http://127.0.0.1:8818/#token=" + token_path.read_text().strip())
        for _ in range(120):
            page.wait_for_timeout(500)
            if watching or errors:
                break
        page.set_viewport_size({"width": 1200, "height": 800})
        page.wait_for_timeout(1500)
        assert not errors, errors
        assert watching, "Flutter did not subscribe to the remote service"
        browser.close()
    finally:
        process.terminate()
        process.wait(timeout=5)
