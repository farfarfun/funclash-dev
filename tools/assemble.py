"""Dispatch assembly with expiring, read-only GitHub artifact URLs."""

import argparse
from contextlib import ExitStack, contextmanager
import json
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import tomllib


def output(*command):
    return subprocess.check_output(command, text=True).strip()


def api(path):
    for delay in (1, 2, 4, 8, 16, 30, 0):
        try:
            data = subprocess.check_output(
                ("gh", "api", "repos/farfarfun/" + path), text=True, stderr=subprocess.PIPE, timeout=30,
            )
            return json.loads(data)
        except subprocess.CalledProcessError as error:
            message = error.stderr or ""
            pending = "/actions/runs/" in path and "HTTP 404" in message
            transient = re.search(r"HTTP (408|429|5[0-9]{2})|timed out|connection reset|unexpected EOF", message)
            if not delay or not (pending or transient):
                raise
        except subprocess.TimeoutExpired:
            if not delay:
                raise
        time.sleep(delay)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def signed_url(url):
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
    return link


SUPPLEMENTS = {
    "windows-x64": "FUNCLASH_WINDOWS_URL",
    "macos-arm64": "FUNCLASH_MACOS_URL",
}


@contextmanager
def engine_grant(repo, engine, mac=False):
    scope = ["--env", "engine-macos"] if mac else []
    prefix = "environments/engine-macos/" if mac else "actions/"
    secret = "FUNROUTE_MAC_URL" if mac else "FUNROUTE_SOURCE_URL"
    entries = api(f"{repo.split('/')[1]}/{prefix}secrets")["secrets"]
    if any(entry["name"] == secret for entry in entries):
        raise SystemExit("An engine validation is already in progress")

    def renew():
        link = signed_url(f"https://api.github.com/repos/farfarfun/funroute/tarball/{engine}")
        if not link.startswith(f"https://codeload.github.com/farfarfun/funroute/legacy.tar.gz/{engine}?"):
            raise SystemExit("Unexpected source archive location")
        subprocess.run(["gh", "secret", "set", secret, "-R", repo, *scope], input=link, text=True, check=True)

    renew()
    try:
        yield renew
    finally:
        subprocess.run(["gh", "secret", "delete", secret, "-R", repo, *scope], check=True)


def await_checkout_jobs(runs):
    for _ in range(24):
        time.sleep(5)
        for run, count in list(runs.items()):
            jobs = api(f"funclash-client/actions/runs/{run}/jobs")["jobs"]
            started = [job for job in jobs if job["name"].startswith("package (")
                       and job["name"] != "package (checks)" and "macos-" not in job["name"]
                       and job["status"] in ("in_progress", "completed")]
            if len(started) >= count:
                del runs[run]
        if not runs:
            break


def await_mac(run, attempt, renew):
    path = f"funclash-client/actions/runs/{run}/attempts/{attempt}/jobs"
    for poll in range(120):
        time.sleep(15)
        jobs = api(path)["jobs"]
        mac = [job for job in jobs if job["name"].startswith("package (macos-")]
        if mac and all(job["status"] in ("in_progress", "completed") for job in mac):
            return
        if jobs and all(job["status"] == "completed" for job in jobs):
            return
        if poll % 8 == 7:
            renew()
            print(f"Renewed macOS checkout grant for run {run}", flush=True)
    raise SystemExit("Timed out waiting for macOS runner")


def build(platform, verify=False, retry=None):
    branch = "feature/next" if verify else "master"
    rust = verify and platform in ("rust", "soak", "version-locks", "harmony-core")
    if verify and platform not in ("rust", "soak", "version-locks", "harmony-core", "all", "checks", "android-arm", "android-arm64", "android-x64",
                                    "linux-x64", "linux-arm64", "windows-x64", "macos-arm64", "macos-x64"):
        raise SystemExit("Only validation targets are allowed")
    repo = "farfarfun/funclash-dev" if rust else "farfarfun/funclash-client"
    head = output("git", "rev-parse", "HEAD")
    if api(f"funclash-dev/commits/{branch}")["sha"] != head:
        raise SystemExit("Push the reviewed workspace first")
    client = output("git", "rev-parse", "HEAD:apps/funclash-client")
    if api(f"funclash-client/commits/{branch}")["sha"] != client:
        raise SystemExit("Client workflow revision differs")
    if platform.startswith("release-") and (not retry or platform[8:] not in SUPPLEMENTS):
        raise SystemExit("Invalid supplemental platform")
    if retry:
        previous = api(f"funclash-client/actions/runs/{retry}")
        workspace = previous["display_title"].rpartition(" ")[2]
        if (previous["path"] != ".github/workflows/native-build.yaml"
                or previous["event"] != "workflow_dispatch" or previous["head_branch"] != branch
                or previous["head_sha"] != client
                or previous["conclusion"] != "failure"
                or previous["display_title"] != f"Native {platform} · {workspace}"
                or not re.fullmatch("[0-9a-f]{40}", workspace)):
            raise SystemExit("Expected a failed matrix with the reviewed workflow revision")
        subprocess.run(["git", "merge-base", "--is-ancestor", workspace, head], check=True)
        subprocess.run(["git", "diff", "--quiet", workspace, head, "--", "apps", "Cargo.toml",
                        "Cargo.lock", "tools/check_bundle.py", "tools/harmony-core.sh"], check=True)
    with ExitStack() as grants, ExitStack() as queued:
        mac_only = platform.startswith(("macos-", "release-macos-"))
        renew_mac = None
        if platform != "checks":
            engine = output("git", "rev-parse", "HEAD:apps/funroute")
            if mac_only or platform == "all" or (platform == "release" and not retry):
                renew_mac = grants.enter_context(engine_grant(repo, engine, mac=True))
            if not mac_only:
                queued.enter_context(engine_grant(repo, engine))
        workflow = "build.yaml" if rust else "native-build.yaml"
        fields = ["-f", "rust=true"] if rust else ["-f", f"workspace={head}", "-f", f"platform={platform}"]
        if rust and platform == "version-locks":
            fields.extend(["-f", "version_locks=true"])
        if rust and platform == "soak":
            fields.extend(["-f", "soak=true"])
        if platform == "harmony-core":
            fields.extend(["-f", "harmony=true"])
        if retry:
            subprocess.run(["gh", "run", "rerun", str(retry), "--failed", "-R", repo], check=True)
            url = previous["html_url"]
        else:
            dispatch = ("gh", "workflow", "run", workflow, "-R", repo, "--ref", branch)
            url = output(*dispatch, *fields)
            if platform == "release":
                base = url.rsplit("/", 1)[-1]
                print("base", url, flush=True)
                for target in SUPPLEMENTS:
                    extra = output(*dispatch, "-f", f"workspace={head}", "-f", f"platform=release-{target}",
                                   "-f", f"panel={base}")
                    print(target, extra, flush=True)
                    if target == "macos-arm64":
                        mac_run = int(extra.rsplit("/", 1)[-1])
                    elif target == "windows-x64":
                        windows_run = int(extra.rsplit("/", 1)[-1])
        print(url, flush=True)
        if platform != "checks":
            run = int(url.rsplit("/", 1)[-1])
            if renew_mac:
                if platform == "all":
                    await_checkout_jobs({run: 4})
                elif platform == "release":
                    await_checkout_jobs({run: 3, windows_run: 1})
                queued.close()
                await_mac(mac_run if platform == "release" else run,
                          previous["run_attempt"] + 1 if retry else 1, renew_mac)
            for _ in range(60):
                time.sleep(5)
                path = f"{repo.split('/')[1]}/actions/runs/{run}"
                if retry:
                    path += f"/attempts/{previous['run_attempt'] + 1}"
                jobs = api(path + "/jobs")["jobs"]
                if verify and not retry:
                    expected = 5 if platform == "all" else 1
                    fetches = [step for job in jobs for step in job.get("steps", [])
                               if step["name"] in ("Fetch pinned engine", "Fetch the pinned engine for packaging")]
                    if sum(step["conclusion"] == "success" for step in fetches) == expected:
                        break
                    if jobs and all(job["status"] == "completed" for job in jobs):
                        raise SystemExit("Engine checkout did not complete")
                    continue
                # Repository secrets are read at queue time. Delivery polls supplemental runs separately.
                if jobs and platform.startswith("release-"):
                    break
                if jobs and all(job["status"] in ("in_progress", "completed") for job in jobs):
                    break
            else:
                if verify:
                    raise SystemExit("Timed out waiting for engine checkout")


def share(repo, secret, product, source="funclash-client"):
    digest = product["digest"].removeprefix("sha256:")
    if product["expired"] or not re.fullmatch("[0-9a-f]{64}", digest):
        raise SystemExit("Missing or expired product")
    url = f"https://api.github.com/repos/farfarfun/{source}/actions/artifacts/{product['id']}/zip"
    link = signed_url(url)
    parsed = urllib.parse.urlsplit(link)
    if parsed.scheme != "https" or not parsed.hostname.endswith(".blob.core.windows.net"):
        raise SystemExit("Unrecognized GitHub artifact host")
    subprocess.run(["gh", "secret", "set", secret, "-R", repo], input=link, text=True, check=True)
    return digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["verify", "build", "retry", "android", "release", "publish"])
    parser.add_argument("run", type=int, nargs="?")
    parser.add_argument("--platform", default="checks")
    parser.add_argument("--android", type=int)
    args = parser.parse_args()
    if args.target in ("build", "verify"):
        build(args.platform, verify=args.target == "verify")
        raise SystemExit(0)
    if not args.run:
        parser.error("a workflow run ID is required")
    if args.target == "retry":
        if args.platform not in ("all", "release", *("release-" + t for t in SUPPLEMENTS)) or args.run <= 0:
            parser.error("retry requires a valid matrix or release batch and a positive run ID")
        build(args.platform, verify=args.platform == "all", retry=args.run)
        raise SystemExit(0)
    batch = args.platform if args.platform != "checks" else "base"
    if batch not in ("base", *SUPPLEMENTS) or (args.target == "android" and batch != "base"):
        parser.error("Unexpected release batch")
    if args.target == "publish":
        repo = "farfarfun/funclash"
        source = f"funclash-dev/actions/runs/{args.run}"
        collected = api(source)
        if (collected["path"] != ".github/workflows/release.yaml" or collected["conclusion"] != "success"
                or not re.fullmatch(rf"Collect {batch} · [0-9a-f]{{40}}", collected["display_title"])):
            raise SystemExit("Expected a successful release collection run")
        bundle = next(a for a in api(source + "/artifacts")["artifacts"] if a["name"] == "release-files")
        digest = share(repo, SUPPLEMENTS.get(batch, "FUNCLASH_RELEASE_URL"), bundle, "funclash-dev")
        subprocess.run(["gh", "workflow", "run", "publish.yaml", "-R", repo, "--ref", "master",
                        "-f", f"run={args.run}", "-f", f"sha256={digest}"], check=True)
        raise SystemExit(0)

    run = api(f"funclash-client/actions/runs/{args.run}")
    platform = "release" if batch == "base" else "release-" + batch
    workspace = run["display_title"].split()[-1]
    if (run["path"] != ".github/workflows/native-build.yaml" or run["event"] != "workflow_dispatch"
            or run["head_branch"] != "master" or run["conclusion"] != "success"
            or run["display_title"] != f"Native {platform} · {workspace}" or not re.fullmatch("[0-9a-f]{40}", workspace)):
        raise SystemExit("Expected a successful native release build")
    if run["head_sha"] != output("git", "rev-parse", "HEAD:apps/funclash-client"):
        raise SystemExit("Client workflow revision differs")
    subprocess.run(["git", "diff", "--exit-code", workspace, "HEAD", "--", "apps", "Cargo.toml",
                    "Cargo.lock", "tools/check_bundle.py", "tools/harmony-core.sh"], check=True)
    artifacts = {a["name"]: a for a in api(f"funclash-client/actions/runs/{args.run}/artifacts")["artifacts"]}
    repo = "farfarfun/funclash" if args.target == "android" else "farfarfun/funclash-dev"
    if api("funclash-dev/commits/master")["sha"] != output("git", "rev-parse", "HEAD"):
        raise SystemExit("Push the pinned workspace first")
    assembly = output("git", "rev-parse", "HEAD:apps/funclash")
    if api("funclash/commits/master")["sha"] != assembly:
        raise SystemExit("Assembly revision differs")
    fields = {"workspace": workspace}
    ref = "master"
    if args.target == "android":
        fields["sha256"] = share(repo, "FUNCLASH_ANDROID_URL", artifacts["native-android"])
    else:
        if (batch == "base") != bool(args.android):
            parser.error("Only the first release batch requires --android")
        fields["batch"] = batch
        with open("Cargo.toml", "rb") as manifest:
            ref = "v" + tomllib.load(manifest)["workspace"]["package"]["version"]
        if api(f"funroute/commits/{ref}")["sha"] != output("git", "rev-parse", "HEAD:apps/funroute"):
            raise SystemExit("Private product tag mismatch")
        if api(f"funclash-dev/commits/{ref}")["sha"] != output("git", "rev-parse", "HEAD"):
            raise SystemExit("Workspace tag mismatch")
        if batch == "base":
            signed = api(f"funclash/actions/runs/{args.android}")
            if (signed["path"] != ".github/workflows/android.yaml" or signed["conclusion"] != "success"
                    or signed["head_sha"] != assembly or signed["display_title"] != f"Android native · {workspace}"):
                raise SystemExit("Unexpected Android signing run")
            files = api(f"funclash/actions/runs/{args.android}/artifacts")["artifacts"]
            apk = next(item for item in files if item["name"] == "android-signed")
            desktop = artifacts["native-desktop"]
            fields["android"] = share(repo, "FUNCLASH_SIGNED_URL", apk, "funclash")
        else:
            platform, arch = batch.split("-")
            desktop = artifacts[f"FunClash-{ref[1:]}-{platform}-native-{arch}"]
        fields["desktop"] = share(repo, SUPPLEMENTS.get(batch, "FUNCLASH_DESKTOP_URL"), desktop)
    command = ["gh", "workflow", "run", args.target + ".yaml", "-R", repo, "--ref", ref]
    for field, value in fields.items():
        command.extend(["-f", f"{field}={value}"])
    subprocess.run(command, check=True)
