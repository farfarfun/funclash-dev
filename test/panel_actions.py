"""Exercise controller actions against a disposable empty or populated service."""
import asyncio
import json
import os
from pathlib import Path
from queue import Queue
from threading import Thread

from aiohttp import web
from playwright.sync_api import sync_playwright

from preview import frame, serve

candidate = os.getenv('CANDIDATE') == Path.cwd().name
output = Path('../screens') / ('after' if candidate else 'before')
calls = []


async def bridge(request):
    socket = web.WebSocketResponse()
    await socket.prepare(request)
    async for message in socket:
        data = json.loads(message.data)
        if 'hello' in data:
            welcome = json.loads(next(frame(message.data)))
            service = welcome['welcome']['config']['service']
            if data['hello']['token'] == 'empty':
                service.update(profiles=[], active=None, startedAt=None)
            await socket.send_json(welcome)
            continue
        call = data['p']
        method = call.get('method')
        if method:
            calls.append((method, call.get('arguments')))
        if method == 'panel.importSubscription':
            service.update(profiles=[{'id': '0', 'label': 'Fixture'}], active='0')
            await socket.send_json({'c': 'core', 'p': {'service': service}})
        if method == 'panel.setRunning':
            service['startedAt'] = 1700000000000 if call['arguments'] else None
            await socket.send_json({'c': 'core', 'p': {'service': service}})
        for response in frame(message.data):
            await socket.send_str(response)
    return socket


ready = Queue()
Thread(target=asyncio.run, args=(serve(ready, bridge),), daemon=True).start()
port = ready.get(timeout=10)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, locale='en-US')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def click(x, y):
        page.mouse.click(x, y)
        page.wait_for_timeout(1100)

    def capture(name):
        page.screenshot(path=output/f'flow-{name}.png')

    page.goto(f'http://127.0.0.1:{port}/#token=fixture')
    page.wait_for_timeout(5000)
    click(100, 120)
    click(534, 160)
    capture('selected')
    assert ('panel.selectProxy', {'profileId': '0', 'group': 'Proxy', 'proxy': 'Tokyo 02'}) in calls
    click(100, 170)
    click(1192, 32)
    capture('updated')
    assert any(method == 'panel.updateSubscription' for method, _ in calls)
    click(100, 80)
    click(*(600, 120) if candidate else (90, 772))
    assert ('panel.setRunning', False) in calls
    print('Selected node, updated subscriptions and stopped the session')
    page.goto('about:blank')
    page.goto(f'http://127.0.0.1:{port}/#token=empty')
    page.wait_for_timeout(5000)
    capture('empty')
    if candidate:
        click(1175, 116)
    else:
        click(100, 122)
        click(740, 468)
    capture('add')
    click(1020, 115)
    capture('link')
    page.keyboard.type('https://example.invalid/fixture')
    page.keyboard.press('Enter')
    page.wait_for_timeout(1700)
    capture('imported')
    assert any(method == 'panel.importSubscription' for method, _ in calls)
    click(90, 772)
    assert ('panel.setRunning', True) in calls
    assert not errors, errors
    print('Imported a subscription and started the new session')
    browser.close()
