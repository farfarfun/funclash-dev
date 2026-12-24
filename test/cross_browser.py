"""Replay the same panel and Wasm requests in Firefox and WebKit."""
import asyncio
import json
from queue import Queue
from threading import Thread

from aiohttp import web
from playwright.sync_api import sync_playwright

from preview import frame, serve


async def bridge(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    async for message in ws:
        data = json.loads(message.data)
        calls.append(data.get("p", data))
        for response in frame(message.data):
            await ws.send_str(response)
    return ws


ready = Queue()
calls = []
Thread(target=asyncio.run, args=(serve(ready, bridge),), daemon=True).start()
port = ready.get(timeout=10)
with sync_playwright() as playwright:
    for engine in (playwright.firefox, playwright.webkit):
        calls.clear()
        browser = engine.launch()
        print(engine.name, browser.version)
        page = browser.new_page(viewport={"width": 1280, "height": 800}, locale="en-US")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{port}/#token=fixture")

        def wait_for(predicate, step):
            for _ in range(200):
                assert not errors, errors
                if predicate():
                    return
                page.wait_for_timeout(100)
            raise AssertionError((step, [list(call) for call in calls]))

        wait_for(lambda: any(c.get("watchTraffic") for c in calls), "traffic")
        assert any("hello" in c for c in calls)
        result = page.evaluate("""() => new Promise((resolve, reject) => {
          const w = new Worker('funclash-worker.js');
          const timer = setTimeout(() => reject(Error('worker timed out')), 10000);
          w.onerror = () => reject(Error('worker failed'));
          w.onmessage = ({data}) => { clearTimeout(timer); w.terminate(); resolve(data); };
          w.postMessage([1, JSON.stringify({op: 'quota', header: 'total=1024'})]);
        })""")
        assert result[0] == 1 and json.loads(result[1])["total"] == 1024
        page.wait_for_timeout(1200)
        page.mouse.click(120, 123)
        wait_for(lambda: any(c.get("method") == "getProxies" for c in calls), "proxies")
        page.wait_for_timeout(1500)
        page.mouse.click(1200, 750)
        wait_for(lambda: len({node for c in calls if c.get("method") == "panel.delays"
                              for node in c["arguments"]["nodes"]}) == 30, "delays")
        assert not errors, errors
        browser.close()
        print("Traffic, worker, proxy list and delay batch passed")
