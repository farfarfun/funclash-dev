"""Render a synthetic session in the compiled Flutter Web panel for visual review."""
import json
import asyncio
from aiohttp import web
from pathlib import Path
from threading import Thread
from queue import Queue
import time

from playwright.sync_api import sync_playwright


def frame(message, nodes_per_city=3):
    data = json.loads(message)
    if "hello" in data:
        now = int(time.time() * 1000)
        profiles = [{"label": label, "id": str(i), "updated": now - i * 600000}
                    for i, label in enumerate(["Home nodes", "Backup nodes", "Streaming", "Lab rules", "Office"])]
        profiles[0]["hasProviders"] = True
        profiles[0]["settings"] = {"airportUrl": "https://example.org", "intervalMinutes": 120, "autoUpdate": True}
        profiles[0]["quota"] = {"download": 190*2**30, "total": 2**40, "expire": int(now/1000) + 864000}
        service = {"supportsProviders": True, "profiles": profiles, "active": "0", "mode": "rule", "startedAt": now-7505000,
                   "supportsAddedRules": True, "supportsDnsOverrides": True, "webDav": {"configured": False}}
        yield (json.dumps({"welcome": {"protocol": 2, "config": {"service": service}}}))
    elif "watchTraffic" in data["p"]:
        if not data["p"]["watchTraffic"]:
            return
        for i in range(60):
            speed = (i % 25 + 12) * 72500
            yield (json.dumps({"c": "core", "p": {"traffic": {"rate": {"down": speed, "up": 421000},
                "total": {"down": 23*2**30, "up": 3*2**30}, "dns": 5380, "requests": 1840, "live": 14}}}))
    else:
        call = data["p"]
        if call["method"] == "panel.delays":
            names = call["arguments"]["nodes"]
            result = {name: 42 + sum(name.encode()) % 200 for name in names}
            yield json.dumps({"c": "core", "p": {"id": call["id"], "result": result}})
            return
        names = [f"{city} {i:02}" for city in ["Tokyo", "Osaka", "Singapore", "Hong Kong", "Taipei", "Seoul",
                                              "Los Angeles", "New York", "London", "Frankfurt"] for i in range(1, nodes_per_city + 1)]
        proxies = {name: {"name":name, "type":"Trojan"} for name in names}
        proxies["Proxy"] = {"name":"Proxy", "type":"Selector", "now": names[0], "all": names}
        proxies["Backup"] = {"name":"Backup", "type":"Selector", "now": names[1], "all": names}
        result = {"getProxies": {"proxies":proxies, "all":["Proxy", "Backup"]}, "panel.activity": [],
                  "panel.getProviders": [
                      {"name":"Office","type":"Proxy","count":30,"updated":1700000000000},
                      {"name":"Work","type":"Rule","count":2800,"updated":1700000000001}],
                  "panel.getAddedRules": {"revision":7, "rules":["DOMAIN,work.example,MATCH","DOMAIN,site.example,DIRECT"]},
                  "panel.getDnsOverrides": {"revision":4, "dns":{"ipv6":True, "nameserver":["1.1.1.1"]}},
                  }.get(call["method"], True)
        yield (json.dumps({"c":"core","p":{"id":call["id"],"result":result}}))


async def bridge(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    async for message in ws:
        for response in frame(message.data):
            await ws.send_str(response)
    return ws


async def serve(port, handler=bridge):
    app = web.Application()
    app.router.add_get("/bridge", handler)
    app.router.add_get("/", lambda request: web.FileResponse("index.html"))
    app.router.add_static("/", Path.cwd())
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", 0).start()
    port.put(runner.addresses[0][1])
    await asyncio.Event().wait()


if __name__ == "__main__":
    ready = Queue()
    Thread(target=asyncio.run, args=(serve(ready),), daemon=True).start()
    port = ready.get(timeout=10)
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel="chrome",args=["--enable-unsafe-swiftshader"])
        output = Path("../screens")
        output.mkdir(exist_ok=True)
        for dark, width, height in [(False,1280,800),(True,390,844)]:
            page=browser.new_page(viewport={"width":width,"height":height},color_scheme="dark" if dark else "light",locale="en-US")
            errors=[]
            requests = []
            page.on("websocket", lambda socket: socket.on(
                "framesent", lambda msg: requests.append(json.loads(msg).get("p", {}))))
            print("Testing", width, height)
            page.on("pageerror", lambda error:(print(error.stack or str(error)), errors.append(str(error))))
            page.on("console",lambda msg: print(msg.type, msg.text[:1200]))
            page.goto(f"http://127.0.0.1:{port}/#token=fixture")
            page.wait_for_timeout(5500)
            page.screenshot(path=output/f"{width}-dashboard.png")
            for name,x,y in [("proxies",120,123),("profiles",120,168),("tools",120,255)] if not dark else [("profiles",200,805)]:
                print("Opening",name)
                page.mouse.click(x,y)
                page.wait_for_timeout(600)
                if name=="proxies":
                    page.mouse.click(1200,750)
                    page.wait_for_timeout(500)
                page.screenshot(path=output/f"{width}-{name}.png")
                if name == "proxies":
                    assert any(worker.url.endswith("/funclash-worker.js") for worker in page.workers)
                    probed = {node for call in requests if call.get("method") == "panel.delays"
                              for node in call["arguments"]["nodes"]}
                    assert len(probed) == 30, len(probed)
                    page.mouse.click(1240, 32)
                    page.wait_for_timeout(450)
                    page.mouse.click(1156, 57)
                    page.wait_for_timeout(800)
                    page.screenshot(path=output/"proxy-settings.png")
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(600)
            if not dark:
                page.mouse.click(120, 123)
                page.wait_for_timeout(600)
                page.mouse.click(1240, 32)
                page.wait_for_timeout(450)
                page.mouse.click(1156, 98)
                page.wait_for_timeout(800)
                page.screenshot(path=output/"providers.png")
                page.mouse.click(920, 157)
                page.wait_for_timeout(600)
                page.mouse.click(1240, 32)
                page.wait_for_timeout(800)
                updates = [r["arguments"] for r in requests if r.get("method") == "panel.updateProvider"]
                proxy = {"profileId":"0","name":"Office","type":"Proxy","updated":1700000000000}
                rule = {"profileId":"0","name":"Work","type":"Rule","updated":1700000000001}
                assert updates == [proxy, proxy, rule], updates
                page.mouse.click(802, 32)
                page.wait_for_timeout(600)
                page.mouse.click(120, 168)
                page.wait_for_timeout(800)
                page.mouse.click(350, 112, button="right")
                page.wait_for_timeout(500)
                page.mouse.click(394, 138)
                page.wait_for_timeout(800)
                page.screenshot(path=output/"profile-editor.png")
                page.mouse.click(845, 435)
                page.wait_for_timeout(800)
                page.mouse.click(1227, 157)
                page.wait_for_timeout(500)
                page.screenshot(path=output/"profile-dns.png")
                page.mouse.click(1240, 32)
                page.wait_for_timeout(800)
                page.mouse.click(845, 515)
                page.wait_for_timeout(800)
                page.screenshot(path=output/"profile-rules.png")
                calls = {r.get("method"): r.get("arguments") for r in requests}
                assert calls.get("panel.setDnsOverrides") == {
                    "profileId": "0", "revision": 4, "dns": {"ipv6": False, "nameserver": ["1.1.1.1"]}}
                assert calls.get("panel.getAddedRules") == "0"
            assert not errors, errors
            page.close()
        for locale, width, height in [("zh-CN", 390, 844), ("ja-JP", 800, 1024)]:
            page = browser.new_page(viewport={"width": width, "height": height}, locale=locale)
            fonts = []
            page.route("https://**", lambda route: route.abort())
            page.on("response", lambda r: fonts.append(r.url) if r.ok and "NotoSans" in r.url else None)
            page.goto(f"http://127.0.0.1:{port}/#token=fixture")
            page.wait_for_timeout(4500)
            assert any("NotoSans" + ("SC" if locale == "zh-CN" else "JP") in url for url in fonts), fonts
            page.screenshot(path=output/f"{locale}-offline.png")
            if locale == "zh-CN":
                page.set_viewport_size({"width": 320, "height": height})
                page.locator("flt-semantics-placeholder").evaluate("el => el.click()")
                for label in ("工具", "设备管理 服务器"):
                    page.get_by_role("button", name=label, exact=True).last.evaluate("el => el.click()")
                    page.wait_for_timeout(600)
                origin = f"http://127.0.0.1:{port}"
                batch = page.get_by_role("checkbox", name=f"批量操作选择设备 · {origin}")
                assert not batch.is_checked()
                assert "正在查看" in page.locator("body").aria_snapshot()
                page.screenshot(path=output/"320-devices.png")
                batch.evaluate("el => el.click()")
                page.wait_for_timeout(500)
                assert batch.is_checked()
                assert "已选择 · 1" in page.locator("body").aria_snapshot()
            page.close()
        browser.close()
