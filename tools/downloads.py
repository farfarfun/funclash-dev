"""Refresh the product README only after GitHub serves the entire verified release."""

import json
from pathlib import Path
import re
import subprocess
import tomllib


def output(*args):
    return subprocess.check_output(args, text=True).strip()


repo = "farfarfun/funclash"
app = Path("apps/funclash")
version = tomllib.loads(Path("Cargo.toml").read_text())["workspace"]["package"]["version"]
release = json.loads(output("gh", "api", f"repos/{repo}/releases/latest"))
if release["tag_name"] != "v" + version or release["draft"] or release["prerelease"]:
    raise SystemExit("Expected the current stable release")
assets = {a["name"]: a for a in release["assets"] if a["state"] == "uploaded" and a["size"] > 0}
files = output("python3", app / "products.py", "files", "--version", version).splitlines()
table = output("python3", app / "products.py", "table", "--version", version)
if set(assets) != set(files) | {"SHA256SUMS"} or not release["body"].replace("\r\n", "\n").startswith(table):
    raise SystemExit("Release contents differ from the product catalog")
links = re.findall(r"\]\((https://github.com/farfarfun/funclash/releases/download/[^)]+)\)", table)
if sorted(links) != sorted(a["browser_download_url"] for a in assets.values()):
    raise SystemExit("Download table does not match published links")
sums = output("gh", "api", f"repos/{repo}/releases/assets/{assets['SHA256SUMS']['id']}",
              "-H", "Accept: application/octet-stream")
if sorted(sums.splitlines()) != sorted(f"{assets[name]['digest'].removeprefix('sha256:')}  {name}" for name in files):
    raise SystemExit("GitHub asset digests differ from SHA256SUMS")
readme = app / "README.md"
text = readme.read_text()
start = text.index("## 下载 v")
end = text.index("## 怎么选", start)
readme.write_text(text[:start] + table + "\n\n" + text[end:])
print(f"Verified {len(links)} links for v{version} and updated {readme}")
