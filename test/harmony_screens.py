"""Capture the released panel using synthetic data at phone and tablet sizes."""
import asyncio
from pathlib import Path
from queue import Queue
from threading import Thread

from aiohttp import web
from playwright.sync_api import sync_playwright

from preview import frame, serve


async def bridge(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    async for message in ws:
        for payload in frame(message.data):
            for source, label in (("Home nodes", "家庭网络"), ("Backup nodes", "备用线路"),
                                  ("Streaming", "影音设备"), ("Lab rules", "测试环境"), ("Office", "办公网络")):
                payload = payload.replace(source, label)
            await ws.send_str(payload)
    return ws


ready = Queue()
Thread(target=asyncio.run, args=(serve(ready, bridge),), daemon=True).start()
port = ready.get(timeout=10)
output = Path("../screens")
output.mkdir(exist_ok=True)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"])
    for device, width, height, scale in [("phone", 360, 640, 3), ("tablet", 1024, 1536, 1.25)]:
        tablet = device == "tablet"
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale,
                                color_scheme="light" if tablet else "dark", locale="zh-CN")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{port}/#token=fixture")
        page.wait_for_timeout(8000)
        for i, name in enumerate(["dashboard", "proxies", "profiles", "tools"]):
            if i:
                x, y = (120, [0, 123, 168, 255][i]) if tablet else (51 + 61 * i, height - 54)
                page.mouse.click(x, y)
                page.wait_for_timeout(900)
            if i == 1:
                x, y = (width - 52, height - 50) if tablet else (width - 85, 32)
                page.mouse.click(x, y)
                page.wait_for_timeout(900)
            page.mouse.move(1, 1)
            page.wait_for_timeout(750)
            page.screenshot(path=output / f"{device}-{i+1}-{name}.png")
        assert not errors, errors
        page.close()
    browser.close()
