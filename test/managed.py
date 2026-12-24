"""Cover desktop ownership, HTTPS sharing and optional Web assets in Linux CI."""

import asyncio
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import select
import socket
import ssl
import subprocess
import sys
import tempfile
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from websockets.asyncio.client import connect as connect_tls
from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect


def read_line(process):
    assert select.select([process.stdout], [], [], 15)[0], "No host response"
    line = process.stdout.readline().strip()
    assert line, "Host terminated"
    return line


def command(process, message):
    process.stdin.write(message + "\n")
    process.stdin.flush()
    return read_line(process)


async def use_link(link, page, stop=None, revoked=False):
    address = urlsplit(link)
    assert address.scheme == "https" and address.port == 8818
    parts = parse_qs(address.fragment)
    origin = "https://" + address.netloc
    pem = ssl.get_server_certificate((address.hostname, address.port), timeout=5)
    digest = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest()
    assert digest == parts["sha256"][0]
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    tls.load_verify_locations(cadata=pem)
    if page:
        with urlopen(origin, context=tls, timeout=5) as response:
            assert response.read() == b"panel"
    async with connect_tls("wss://" + address.netloc + "/bridge", origin=origin, ssl=tls, proxy=None) as ws:
        await ws.send(json.dumps({"hello": {"protocol": 2, "token": parts["token"][0]}}))
        if revoked:
            assert json.loads(await asyncio.wait_for(ws.recv(), 5))["reject"]["reason"] == "badToken"
            return
        assert json.loads(await asyncio.wait_for(ws.recv(), 5))["welcome"]["protocol"] == 2
        if stop:
            assert command(stop, "off") == "off"
            try:
                await asyncio.wait_for(ws.recv(), 5)
            except ConnectionClosed:
                return
            raise AssertionError("Sharing remained connected after shutdown")


addresses = subprocess.check_output(["hostname", "-I"], text=True).split()
networks = [ipaddress.ip_network(s) for s in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
ip = next(a for a in addresses if any(ipaddress.ip_address(a) in n for n in networks))
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    web = root / "web"
    data = root / "data"
    env = dict(os.environ, FUNCLASH_WEB=str(web), FUNCLASH_DATA=str(data), no_proxy="*")
    with subprocess.Popen([sys.argv[1], "managed"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True, env=env) as child:
        try:
            local = urlsplit(read_line(child))
            assert local.hostname == "127.0.0.1"
            assert command(child, "0.0.0.0") == "error"
            assert command(child, "127.0.0.1") == "error"
            link = command(child, ip)
            assert "token=" not in link
            with connect("ws://" + local.netloc + "/bridge", origin="http://" + local.netloc) as owner:
                token = parse_qs(local.fragment)["token"][0]
                owner.send(json.dumps({"hello": {"protocol": 2, "token": token}}))
                assert json.loads(owner.recv(5))["welcome"]["config"]["owner"]
                peer = None
                for _ in range(3):
                    if peer:
                        assert command(child, ip) == link
                        asyncio.run(use_link(link + "&token=" + peer, page=False, revoked=True))
                    owner.send(json.dumps({"c": "core", "p": {"id": "x", "method": "panel.pair", "arguments": "phone"}}))
                    peer = json.loads(owner.recv(5))["p"]["result"]
                    asyncio.run(use_link(link + "&token=" + peer, page=False, stop=child))
                    owner.send(json.dumps({"c": "core", "p": {"id": "y", "method": "panel.devices"}}))
                    assert json.loads(owner.recv(5))["p"]["result"] == []
                    with socket.socket() as probe:
                        probe.settimeout(2)
                        assert probe.connect_ex((ip, 8818)) != 0
            with socket.create_connection((local.hostname, local.port), timeout=3):
                pass
            child.stdin.close()
            assert child.wait(timeout=8) == 0
        finally:
            if child.poll() is None:
                child.terminate()

    web.mkdir()
    (web / "index.html").write_text("panel")
    with subprocess.Popen([sys.argv[1], "lan", ip], env=env) as server:
        try:
            path = data / "panel.link"
            for _ in range(150):
                assert server.poll() is None
                if path.exists():
                    break
                time.sleep(0.05)
            assert path.stat().st_mode & 0o077 == 0
            assert path.read_text().endswith(urlsplit(link).fragment)
            asyncio.run(use_link(path.read_text(), page=True))
        finally:
            server.terminate()
