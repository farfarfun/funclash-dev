"""Capture the same sanitized controller session across three window sizes."""
import asyncio
import os
from pathlib import Path
from queue import Queue
from threading import Thread

from playwright.sync_api import sync_playwright

from preview import serve

ready = Queue()
Thread(target=asyncio.run, args=(serve(ready),), daemon=True).start()
port = ready.get(timeout=10)
candidate = os.getenv('CANDIDATE') == Path.cwd().name
output = Path('../screens') / ('after' if candidate else 'before')
output.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
    for width, height in [(360, 800), (800, 1024), (1280, 800)]:
        errors = []
        page = browser.new_page(viewport={'width': width, 'height': height},
                                color_scheme='dark' if width == 360 else 'light', locale='zh-CN')
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(f'http://127.0.0.1:{port}/#token=fixture')
        page.wait_for_timeout(5500)
        phone = width == 360
        nav = 38 if width == 800 else 110
        for name, point in [
            ('dashboard', None),
            ('proxies', (113, 758) if phone else (nav, 123)),
            ('profiles', (176, 758) if phone else (nav, 167)),
            ('settings', (238, 758) if phone else (nav, 255)),
        ]:
            if point:
                page.mouse.click(*point)
                page.wait_for_timeout(850)
            page.screenshot(path=output/f'{width}-{name}.png')
        if width == 1280:
            page.mouse.click(365, 144 if candidate else 270)
            page.wait_for_timeout(1100)
            page.screenshot(path=output/'1280-devices.png')
        assert not errors, errors
        page.close()
    browser.close()
