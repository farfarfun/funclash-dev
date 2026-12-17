"""Dispatch assembly with expiring, read-only GitHub artifact URLs."""

import argparse
import json
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import tomllib


def output(*command):
    return subprocess.check_output(command, text=True).strip()


def api(path):
    return json.loads(output("gh", "api", "repos/farfarfun/" + path))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def share(repo, secret, product, source="funroute"):
    digest = product["digest"].removeprefix("sha256:")
    if product["expired"] or not re.fullmatch("[0-9a-f]{64}", digest):
        raise SystemExit("Missing or expired product")
    url = f"https://api.github.com/repos/farfarfun/{source}/actions/artifacts/{product['id']}/zip"
    token = output("gh", "auth", "token", "--hostname", "github.com")
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    try:
        urllib.request.build_opener(NoRedirect()).open(request, timeout=30)
    except urllib.error.HTTPError as error:
        if error.code != 302:
            raise
        link = error.headers["Location"]
    else:
        raise SystemExit("Expected a signed download URL")
    parsed = urllib.parse.urlsplit(link)
    if parsed.scheme != "https" or not parsed.hostname.endswith(".blob.core.windows.net"):
        raise SystemExit("Unrecognized GitHub artifact host")
    subprocess.run(["gh", "secret", "set", secret, "-R", repo], input=link, text=True, check=True)
    return digest


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("target", choices=["linux", "macos", "android", "release", "publish"])
parser.add_argument("run", type=int)
parser.add_argument("--panel", type=int)
parser.add_argument("--linux", type=int)
parser.add_argument("--macos", type=int)
parser.add_argument("--android", type=int)
args = parser.parse_args()
if args.target == "publish":
    repo = "farfarfun/funclash"
    source = f"funclash-dev/actions/runs/{args.run}"
    collected = api(source)
    if collected["path"] != ".github/workflows/release.yaml" or collected["conclusion"] != "success":
        raise SystemExit("Expected a successful release collection run")
    bundle = next(a for a in api(source + "/artifacts")["artifacts"] if a["name"] == "release-files")
    digest = share(repo, "FUNCLASH_RELEASE_URL", bundle, "funclash-dev")
    subprocess.run(["gh", "workflow", "run", "publish.yaml", "-R", repo, "--ref", "master",
                    "-f", f"run={args.run}", "-f", f"sha256={digest}"], check=True)
    raise SystemExit(0)

run = api(f"funroute/actions/runs/{args.run}")
workspace = run["display_title"].split()[-1]
if (run["path"] != ".github/workflows/products.yml" or run["event"] != "workflow_dispatch"
        or run["head_branch"] != "master" or not re.fullmatch("[0-9a-f]{40}", workspace)):
    raise SystemExit("Unexpected private build")
if run["head_sha"] != output("git", "rev-parse", "HEAD:apps/funroute"):
    raise SystemExit("Engine revision differs")
for name in ["Cargo.toml", "Cargo.lock", "apps/funroute", "apps/funclash-api", "apps/funclash-cli"]:
    if output("git", "rev-parse", f"{workspace}:{name}") != output("git", "rev-parse", f"HEAD:{name}"):
        raise SystemExit("Private build differs at " + name)
artifacts = {a["name"]: a for a in api(f"funroute/actions/runs/{args.run}/artifacts")["artifacts"]}
repo = "farfarfun/funclash" if args.target == "android" else "farfarfun/funclash-dev"
workflow = "native" if args.target == "macos" else args.target
head = output("git", "rev-parse", "HEAD")
if api("funclash-dev/commits/master")["sha"] != head:
    raise SystemExit("Push the pinned workspace first")
if args.target == "android" and api("funclash/commits/master")["sha"] != output("git", "rev-parse", "HEAD:apps/funclash"):
    raise SystemExit("Assembly revision differs")
fields = {}
ref = "master"
if args.target == "release":
    if not (args.android and args.linux and args.macos):
        parser.error("release requires --android, --linux and --macos")
    if run["conclusion"] != "success":
        raise SystemExit("Private product build failed")
    with open("Cargo.toml", "rb") as manifest:
        ref = "v" + tomllib.load(manifest)["workspace"]["package"]["version"]
    if api(f"funroute/commits/{ref}")["sha"] != run["head_sha"]:
        raise SystemExit("Private product tag mismatch")
    if api(f"funclash-dev/commits/{ref}")["sha"] != head:
        raise SystemExit("Workspace tag mismatch")
    signed = api(f"funclash/actions/runs/{args.android}")
    if (signed["path"] != ".github/workflows/android.yaml" or signed["conclusion"] != "success"
            or signed["head_sha"] != output("git", "rev-parse", "HEAD:apps/funclash")):
        raise SystemExit("Unexpected Android signing run")
    android_head = signed["display_title"].split()[-1]
    if not re.fullmatch("[0-9a-f]{40}", android_head):
        raise SystemExit("Unexpected Android workspace")
    subprocess.run(["git", "diff", "--exit-code", android_head, "HEAD", "--", "apps", "Cargo.toml", "Cargo.lock"], check=True)
    files = api(f"funclash/actions/runs/{args.android}/artifacts")["artifacts"]
    apk = next(item for item in files if item["name"] == "android-signed")
    fields.update(linux=args.linux, macos=args.macos)
    fields["android"] = share(repo, "FUNCLASH_SIGNED_URL", apk, "funclash")
elif args.target == "linux":
    if not args.panel:
        parser.error("--panel is required for Linux")
    fields["panel"] = args.panel
    for arch in ["x64", "arm64"]:
        fields[arch] = share(repo, f"FUNCLASH_LINUX_{arch.upper()}_URL", artifacts["linux-" + arch])
else:
    if args.target == "android":
        fields["workspace"] = head
    fields["sha256"] = share(repo, f"FUNCLASH_{args.target.upper()}_URL", artifacts[args.target + "-arm64"])
command = ["gh", "workflow", "run", workflow + ".yaml", "-R", repo, "--ref", ref]
for field, value in fields.items():
    command.extend(["-f", f"{field}={value}"])
subprocess.run(command, check=True)
