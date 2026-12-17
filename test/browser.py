"""Launch the packaged Flutter app and verify the browser subscribes to the Rust host."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

from playwright.sync_api import sync_playwright


with tempfile.TemporaryDirectory() as home, sync_playwright() as playwright:
    env = dict(os.environ, FUNCLASH_DATA=home, FUNCLASH_LISTEN="127.0.0.1:8818")
    process = subprocess.Popen(["./funclash-cli", "serve"], cwd="bundle", env=env)
    try:
        token_path = Path(home, "panel.token")
        for _ in range(100):
            assert process.poll() is None
            if token_path.exists():
                break
            time.sleep(0.05)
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
