"""Replay a large Web session against a built controller in Chromium."""
import asyncio
import json
import os
from pathlib import Path
from queue import Queue
from threading import Event, Thread
from time import perf_counter

from aiohttp import web
from playwright.sync_api import sync_playwright

from preview import frame, serve


nodes = int(os.getenv('NODES', '5000'))
assert nodes in (5000, 10000, 20000)
print('node_count', nodes)


async def bridge(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    watching = False

    async def stream():
        sample = next(frame('{"p":{"watchTraffic":true}}'))
        while not ws.closed:
            if watching:
                await ws.send_str(sample)
            await asyncio.sleep(0.25)

    task = asyncio.create_task(stream())
    try:
        async for message in ws:
            payload = json.loads(message.data).get('p', {})
            if 'watchTraffic' in payload:
                watching = payload['watchTraffic']
            else:
                for response in frame(message.data, nodes // 10):
                    await ws.send_str(response)
    finally:
        task.cancel()
        disconnected.set()
    return ws


disconnected = Event()
ready = Queue()
Thread(target=asyncio.run, args=(serve(ready, bridge),), daemon=True).start()
port = ready.get(timeout=10)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, locale='en-US')
    cdp = page.context.new_cdp_session(page)
    cdp.send('Performance.enable')
    errors, traffic, watches = [], [], []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def received(message):
        if 'traffic' in json.loads(message).get('p', {}):
            traffic.append(len(message))

    def sent(message):
        data = json.loads(message).get('p', {})
        if 'watchTraffic' in data:
            watches.append(data['watchTraffic'])

    def attach(socket):
        socket.on('framereceived', received)
        socket.on('framesent', sent)

    def metrics():
        return {v['name']: v['value'] for v in cdp.send('Performance.getMetrics')['metrics']}

    results = {}

    def sample(state):
        page.wait_for_timeout(600)
        traffic.clear()
        start = metrics()
        page.wait_for_timeout(3000)
        end = metrics()
        cpu = 100 * (end['TaskDuration'] - start['TaskDuration']) / (end['Timestamp'] - start['Timestamp'])
        print(state, 'renderer_task_pct', round(cpu, 2), 'js_heap_mib', round(end['JSHeapUsedSize']/2**20, 1),
              'traffic_frames', len(traffic), 'payload_bytes', sum(traffic), 'watch', watches)
        if state == 'hidden':
            results['Hidden JS heap (MiB)'] = round(end['JSHeapUsedSize'] / 2**20, 1)
        return len(traffic)

    page.on('websocket', attach)
    start = perf_counter()
    page.goto(f'http://127.0.0.1:{port}/#token=fixture')
    for _ in range(300):
        page.wait_for_timeout(50)
        if traffic:
            break
    assert traffic, errors
    results['First sample (ms)'] = round((perf_counter()-start)*1000)
    print('cold_to_first_sample_ms', results['First sample (ms)'])
    assert sample('visible')
    for hidden in [True, False]:
        page.evaluate("""hidden => {
          Object.defineProperty(document,'hidden',{configurable:true,value:hidden});
          Object.defineProperty(document,'visibilityState',{configurable:true,value:hidden?'hidden':'visible'});
          document.dispatchEvent(new Event('visibilitychange'));
        }""", hidden)
        count = sample('hidden' if hidden else 'resumed')
        if not hidden:
            assert count
        else:
            assert count == 0, watches
    page.mouse.click(120, 123)
    page.wait_for_timeout(1000)
    page.mouse.move(720, 400)
    page.evaluate("""() => {
      window.framesMs = [];
      let last = performance.now();
      requestAnimationFrame(function tick(t) {
        window.framesMs.push(t-last); last=t; requestAnimationFrame(tick);
      });
    }""")
    for _ in range(30):
        page.mouse.wheel(0, 240)
        page.wait_for_timeout(45)
    frames = sorted(page.evaluate('window.framesMs'))
    results['Scroll P95 (ms)'] = round(frames[int(.95*len(frames))], 1)
    print('scroll_frames', len(frames), 'p95_ms', results['Scroll P95 (ms)'])
    def exercise(name, action):
        page.evaluate('window.framesMs = []')
        action()
        page.wait_for_timeout(1500)
        frames = page.evaluate('window.framesMs')
        print(name, 'frames', len(frames), 'max_ms', round(max(frames), 1))

    page.mouse.click(268, 88)
    page.wait_for_timeout(500)
    tabs = dict(x=243, y=103, width=180, height=12)
    before = page.screenshot(clip=tabs)
    second_tab = 390
    exercise('switch_group', lambda: page.mouse.click(second_tab, 88))
    assert page.screenshot(clip=tabs) != before, 'tab did not change'
    cards = dict(x=235, y=130, width=800, height=350)
    page.mouse.click(1152, 32)
    page.wait_for_timeout(700)
    before = page.screenshot(clip=cards)
    exercise('search', lambda: page.keyboard.type(f'Frankfurt {nodes // 10}'))
    assert page.screenshot(clip=cards) != before, 'search did not change cards'
    assert not errors, errors
    page.close()
    assert disconnected.wait(5), 'connection remained after closing the panel'
    print('panel_closed', 'disconnected')
    browser.close()

if os.getenv('SAMPLE'):
    reference = Path(os.environ['RUNNER_TEMP']) / f'baseline-{nodes}.json'
    if os.environ['SAMPLE'] == 'baseline':
        reference.write_text(json.dumps(results))
    else:
        baseline = json.loads(reference.read_text())
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
            for metric, value in results.items():
                print(f'| {nodes} | {metric} | {baseline[metric]} | {value} |', file=summary)
        for metric, value in results.items():
            assert value <= baseline[metric] * 1.5, (nodes, metric, baseline[metric], value)
