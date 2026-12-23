"""Replay a large Web session against a built controller in Chromium."""
import asyncio
import json
import os
from pathlib import Path
from queue import Queue
from statistics import median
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
    service = json.loads(next(frame('{"hello":{}}')))['welcome']['config']['service']
    selection = 'first'
    channel.put((asyncio.get_running_loop(), ws, service))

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
            if payload.get('method') == 'getProxies':
                args = payload.get('arguments') or {}
                if change.is_set():
                    selection = 'second'
                if args.get('revision') == 'fixture':
                    result = {'revision': 'fixture', 'selectionRevision': selection}
                    if args.get('selectionRevision') == selection:
                        result['unchanged'] = True
                    else:
                        result['selections'] = {'Proxy': 'Tokyo 03', 'Backup': 'Tokyo 02'}
                else:
                    result = json.loads(next(frame(message.data, nodes // 10)))['p']['result']
                    result.update(revision='fixture', selectionRevision=selection)
                response = json.dumps({'c': 'core', 'p': {'id': payload['id'], 'result': result}})
                if measure.is_set():
                    gate = asyncio.Event()
                    pending.put((gate, len(response.encode()), result))
                    await asyncio.wait_for(gate.wait(), 15)
                await ws.send_str(response)
            elif 'watchTraffic' in payload:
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
channel = Queue()
pending = Queue()
change = Event()
measure = Event()
measure.set()
Thread(target=asyncio.run, args=(serve(ready, bridge),), daemon=True).start()
port = ready.get(timeout=10)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
    page = browser.new_page(viewport={'width': 1280, 'height': 800}, locale='en-US')
    cdp = page.context.new_cdp_session(page)
    cdp.send('Performance.enable')
    errors, traffic, watches, responses, calls = [], [], [], [], []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def received(message):
        data = json.loads(message).get('p', {})
        if 'traffic' in data:
            traffic.append(len(message))
        elif 'result' in data:
            responses.append(len(message.encode()))

    def sent(message):
        data = json.loads(message).get('p', {})
        if 'method' in data:
            calls.append((data['method'], data.get('arguments')))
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
            cdp.send('HeapProfiler.collectGarbage')
            results['Hidden JS heap after GC (MiB)'] = round(metrics()['JSHeapUsedSize'] / 2**20, 1)
        return len(traffic)

    def start_sampling():
        cdp.send('HeapProfiler.startSampling', {
            'samplingInterval': 4096, 'includeObjectsCollectedByMajorGC': True,
            'includeObjectsCollectedByMinorGC': True,
        })

    def stop_sampling(label):
        profile = cdp.send('HeapProfiler.stopSampling')['profile']
        allocated = sum(sample['size'] for sample in profile['samples'])
        results[label + ' sampled JS allocation (KiB)'] = round(allocated / 1024)

    def capture(label, expected):
        gate, size, data = pending.get(timeout=15)
        assert expected in data, (label, list(data))
        measure.clear()
        start_sampling()
        before = metrics()
        start = perf_counter()
        loop.call_soon_threadsafe(gate.set)
        page.wait_for_function('window.proxyPainted', timeout=10000)
        elapsed = (perf_counter() - start) * 1000
        after = metrics()
        stop_sampling(label)
        results[label + ' response to two frames (ms)'] = round(elapsed, 1)
        results[label + ' renderer task (ms)'] = round(1000 * (after['TaskDuration'] - before['TaskDuration']), 1)
        results[label + ' response (bytes)'] = size
        print(label, {k: v for k, v in results.items() if k.startswith(label)})
        return start

    def card_fills():
        # Sample the background clear of the node name, checkmark and delay chip.
        return tuple(page.screenshot(clip=dict(x=x, y=155, width=8, height=8)) for x in (360, 774))

    page.add_init_script("""window.WebSocket = class extends WebSocket {
      constructor(...args) {
        super(...args);
        this.addEventListener('message', event => {
          if (typeof event.data === 'string' && event.data.includes('"selectionRevision"')) {
            requestAnimationFrame(() => requestAnimationFrame(() => window.proxyPainted = true));
          }
        });
      }
    }""")
    page.on('websocket', attach)
    start = perf_counter()
    page.goto(f'http://127.0.0.1:{port}/#token=fixture')
    loop, socket, service = channel.get(timeout=15)
    capture('First', 'proxies')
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
    for label, key in [('Unchanged', 'unchanged'), ('Selection', 'selections')]:
        page.evaluate('window.proxyPainted = false')
        if key == 'selections':
            selected, idle = card_fills()
            assert selected != idle, 'Tokyo 01 was not visibly selected'
            change.set()
        measure.set()
        asyncio.run_coroutine_threadsafe(
            socket.send_json({'c': 'core', 'p': {'service': service}}), loop,
        ).result(timeout=5)
        sent_at = capture(label, key)
        if key == 'selections':
            while card_fills() != (idle, selected):
                assert perf_counter() - sent_at < 5, 'selection did not move to Tokyo 03'
            results['Selection confirmed by screenshot (ms)'] = round((perf_counter() - sent_at) * 1000, 1)
        page.wait_for_timeout(500)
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
        responses.clear()
        calls.clear()
        start_sampling()
        initial = metrics()
        action()
        page.wait_for_timeout(1500)
        end = metrics()
        stop_sampling(name)
        results[name + ' response (bytes)'] = sum(responses)
        results[name + ' renderer task (ms)'] = round(1000 * (end['TaskDuration'] - initial['TaskDuration']), 1)
        frames = page.evaluate('window.framesMs')
        results[name + ' max frame (ms)'] = round(max(frames), 1)
        print(name, 'frames', len(frames), 'max_ms', round(max(frames), 1))

    page.mouse.click(268, 88)
    page.wait_for_timeout(500)
    tabs = dict(x=243, y=103, width=180, height=12)
    before = page.screenshot(clip=tabs)
    second_tab = 390
    exercise('switch_group', lambda: page.mouse.click(second_tab, 88))
    assert page.screenshot(clip=tabs) != before, 'tab did not change'
    cards = dict(x=235, y=130, width=800, height=350)
    def probes():
        return [node for method, args in calls if method == 'panel.delays' for node in args['nodes']]

    exercise('delay', lambda: page.mouse.click(414, 192))
    assert probes() == ['Tokyo 01'] and results['delay response (bytes)'], probes()
    page.mouse.click(1240, 32)
    page.wait_for_timeout(450)
    page.mouse.click(1156, 57)
    page.wait_for_timeout(800)
    exercise('sort', lambda: page.mouse.click(1050, 230))
    page.mouse.click(1244, 32)
    page.wait_for_timeout(700)
    calls.clear()
    page.mouse.click(414, 192)
    page.wait_for_timeout(800)
    assert probes() == ['Frankfurt 01'], probes()
    page.mouse.click(1152, 32)
    page.wait_for_timeout(700)
    before = page.screenshot(clip=cards)
    exercise('search', lambda: page.keyboard.type(f'Frankfurt {nodes // 10}'))
    assert page.screenshot(clip=cards) != before, 'search did not change cards'
    page.keyboard.press('Control+a')
    page.keyboard.type('No such proxy')
    page.keyboard.press('Control+a')
    page.keyboard.press('Backspace')
    page.wait_for_timeout(900)
    assert page.screenshot(clip=cards) == before, 'cleared query restored stale results'
    assert not errors, errors
    page.close()
    assert disconnected.wait(5), 'connection remained after closing the panel'
    print('panel_closed', 'disconnected')
    browser.close()

if os.getenv('SAMPLE'):
    folder = Path(os.environ['RUNNER_TEMP'])
    sample_id = os.environ['SAMPLE']
    iteration = int(os.environ.get('ROUND', '1'))
    (folder / f'{sample_id}-{nodes}-{iteration}.json').write_text(json.dumps(results))
    if sample_id == 'candidate' and iteration == 3:
        def medians(label):
            rounds = [json.loads((folder / f'{label}-{nodes}-{i}.json').read_text()) for i in range(1, 4)]
            return {key: median(run[key] for run in rounds) for key in results}

        baseline = medians('baseline')
        results = medians('candidate')
        print('median', nodes, baseline, results)
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
            for metric, value in results.items():
                print(f'| {nodes} | {metric} | {baseline[metric]} | {value} |', file=summary)
        for metric in ('First sample (ms)', 'Hidden JS heap (MiB)', 'Scroll P95 (ms)',
                       'Selection response to two frames (ms)'):
            value = results[metric]
            assert value <= baseline[metric] * 1.5, (nodes, metric, baseline[metric], value)
