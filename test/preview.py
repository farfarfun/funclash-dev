"""Render a synthetic session in the compiled Flutter Web panel for visual review."""
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import time

from playwright.sync_api import sync_playwright


def frame(ws, message):
    data = json.loads(message)
    if "hello" in data:
        now = int(time.time() * 1000)
        profiles = [{"label": label, "id": str(i), "updated": now - i * 600000}
                    for i, label in enumerate(["Home nodes", "Backup nodes", "Streaming", "Lab rules", "Office"])]
        profiles[0]["quota"] = {"download": 190*2**30, "total": 2**40, "expire": int(now/1000) + 864000}
        service = {"profiles": profiles, "active": "0", "mode": "rule", "startedAt": now-7505000,
                   "webDav": {"configured": False}}
        ws.send(json.dumps({"welcome": {"protocol": 2, "config": {"service": service}}}))
    elif "watchTraffic" in data["p"]:
        for i in range(60):
            speed = (i % 25 + 12) * 72500
            ws.send(json.dumps({"c": "core", "p": {"traffic": {"rate": {"down": speed, "up": 421000},
                "total": {"down": 23*2**30, "up": 3*2**30}, "dns": 5380, "requests": 1840, "live": 14}}}))
    else:
        call = data["p"]
        names = [f"{city} {i:02}" for city in ["Tokyo", "Osaka", "Singapore", "Hong Kong", "Taipei", "Seoul",
                                              "Los Angeles", "New York", "London", "Frankfurt"] for i in range(1,4)]
        proxies = {name: {"type":"Trojan"} for name in names}
        proxies["Proxy"] = {"now": names[0], "all": names}
        result = {"getProxies": {"proxies":proxies}, "panel.activity": [],
                  "panel.delays": {name: 56 + i*13 for i,name in enumerate(names)}}.get(call["method"], True)
        ws.send(json.dumps({"c":"core","p":{"id":call["id"],"result":result}}))


def route(ws):
    ws.on_message(lambda data: frame(ws, data))


with ThreadingHTTPServer(("127.0.0.1",0),SimpleHTTPRequestHandler) as server, sync_playwright() as playwright:
    Thread(target=server.serve_forever, daemon=True).start()
    browser=playwright.chromium.launch(channel="chrome",args=["--enable-unsafe-swiftshader"])
    output = Path("../screens")
    output.mkdir(exist_ok=True)
    for dark, width, height in [(False,1280,800),(True,390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},color_scheme="dark" if dark else "light",locale="en-US")
        errors=[]
        page.on("pageerror", lambda error:errors.append(str(error)))
        page.route_web_socket("**/bridge",route)
        page.goto(f"http://127.0.0.1:{server.server_port}/#token=fixture")
        page.wait_for_timeout(5500)
        assert not errors, errors
        page.screenshot(path=output/f"{width}-dashboard.png")
        for name,x,y in [("proxies",120,123),("profiles",120,168),("tools",120,255)] if not dark else [("profiles",200,805)]:
            page.mouse.click(x,y)
            page.wait_for_timeout(600)
            if name=="proxies":
                page.mouse.click(1200,750)
                page.wait_for_timeout(500)
            page.screenshot(path=output/f"{width}-{name}.png")
        assert not errors, errors
        page.close()
    browser.close()
    server.shutdown()
