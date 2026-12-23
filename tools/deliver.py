"""Coordinate tagged native releases with gh. Only Actions handles binaries."""

import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import time
import tomllib

from assemble import SUPPLEMENTS, api as github, output, share

CLIENT = "funclash-client"
DEV = "funclash-dev"
APP = "funclash"


def api(repo, path):
    return github(f"{repo}/{path}")


def unassigned(job):
    return job["conclusion"] == "cancelled" and not job.get("steps") and not job.get("runner_id")


def retryable(jobs):
    failed = [job for job in jobs if job["conclusion"] in ("failure", "cancelled", "timed_out")]
    return bool(failed) and all(
        unassigned(job)
        or any(step["name"] == "Fetch the pinned engine for packaging" and step["conclusion"] == "failure"
               for step in job.get("steps", []))
        for job in failed
    )


def elapsed(start, end):
    return int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds())


def report(info, jobs):
    print(info["html_url"], info["conclusion"], info["updated_at"], flush=True)
    for job in jobs:
        if unassigned(job) and job.get("created_at") and job.get("completed_at"):
            queued = elapsed(job["created_at"], job["completed_at"])
            print(job["name"], f"queue={queued}s execution=0s (no runner)")
            continue
        if not job.get("started_at") or not job.get("completed_at") or job["conclusion"] == "skipped":
            continue
        if elapsed(job["created_at"], job["completed_at"]) < 0:
            print(job["name"], "reused from previous attempt")
            continue
        queued = max(0, elapsed(job["created_at"], job["started_at"]))
        duration = elapsed(job["started_at"], job["completed_at"])
        print(job["name"], f"queue={queued}s execution={duration}s")
        for step in job.get("steps", []):
            if (step["conclusion"] != "skipped" and step.get("started_at") and step.get("completed_at")
                    and step["name"].startswith(("Fetch the pinned engine", "Generate public",
                                                 "Restore matching", "Compile the native",
                                                 "Build the desktop panel", "Stage the matching",
                                                 "Smoke test ", "Compare signed ARM64 APKs",
                                                 "Check the ", "Verify ", "Sign and ", "Attest the ",
                                                 "Publish downloads"))):
                print(" ", step["name"], elapsed(step["started_at"], step["completed_at"]), "s")


def advance(repo, run, platform, attempt):
    path = f"actions/runs/{run}"
    info = api(repo, path)
    if info["status"] != "completed" or info["run_attempt"] <= attempt:
        return attempt
    jobs = api(repo, path + "/jobs")["jobs"]
    report(info, jobs)
    if info["conclusion"] == "success":
        return None
    attempt = info["run_attempt"]
    if attempt >= 3 or info["conclusion"] != "failure" or not retryable(jobs):
        raise RuntimeError(f"Review failed run {run}")
    if platform:
        subprocess.run(["python3", "tools/assemble.py", "retry", str(run), "--platform", platform], check=True)
    else:
        subprocess.run(["gh", "run", "rerun", str(run), "--failed", "-R", f"farfarfun/{repo}"], check=True)
    return attempt


def wait(repo, run, platform=None):
    attempt = 0
    for _ in range(360):
        attempt = advance(repo, run, platform, attempt)
        if attempt is None:
            return
        time.sleep(20)
    raise TimeoutError(run)


def dispatch(repo, secrets, *command):
    names = {item["name"] for item in api(repo, "actions/secrets")["secrets"]}
    if names.intersection(secrets):
        raise RuntimeError("Another transfer is in progress")
    try:
        url = output(*command)
        print(url, flush=True)
        run = int(url.rsplit("/", 1)[-1])
        wait(repo, run)
        return run
    finally:
        for item in api(repo, "actions/secrets")["secrets"]:
            if item["name"] in secrets:
                subprocess.run(["gh", "secret", "delete", item["name"], "-R", f"farfarfun/{repo}"], check=True)


def publish(run, *fields):
    assembler = ["python3", "tools/assemble.py"]
    collect = dispatch(DEV, ["FUNCLASH_DESKTOP_URL", "FUNCLASH_SIGNED_URL"],
                       *assembler, "release", str(run), *fields)
    dispatch(APP, ["FUNCLASH_RELEASE_URL"], *assembler, "publish", str(collect))


def initial(run, previous):
    wait(CLIENT, run, "release")
    signed = dispatch(APP, ["FUNCLASH_ANDROID_URL"], "python3", "tools/assemble.py", "android", str(run))
    files = api(APP, f"actions/runs/{signed}/artifacts")["artifacts"]
    apk = next(item for item in files if item["name"] == "android-signed")
    secret = "FUNCLASH_UPGRADE_URL"
    if any(item["name"] == secret for item in api(DEV, "actions/secrets")["secrets"]):
        raise RuntimeError("Upgrade already in progress")
    try:
        digest = share("farfarfun/" + DEV, secret, apk, APP)
        url = output("gh", "workflow", "run", "upgrade.yaml", "--ref", "master",
                     "-f", f"previous={previous}", "-f", f"android={digest}")
        print(url, flush=True)
        wait(DEV, int(url.rsplit("/", 1)[-1]))
    finally:
        subprocess.run(["gh", "secret", "delete", secret, "-R", "farfarfun/" + DEV], check=True)
    publish(run, "--android", str(signed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=int)
    for name in SUPPLEMENTS:
        parser.add_argument("--" + name, type=int)
    args = parser.parse_args()
    version = tomllib.loads(Path("Cargo.toml").read_text())["workspace"]["package"]["version"]
    tag = "v" + version
    if api(DEV, "commits/" + tag)["sha"] != output("git", "rev-parse", "HEAD"):
        raise SystemExit("Tag the reviewed workspace before delivery")
    latest = api(APP, "releases/latest")["tag_name"]
    if not any(vars(args).values()):
        parser.error("Expected a base or supplemental run")
    if args.base:
        started = api(CLIENT, f"actions/runs/{args.base}")["created_at"]
        if tuple(map(int, latest[1:].split("."))) >= tuple(map(int, version.split("."))):
            raise SystemExit("Expected a newer release")
        initial(args.base, latest[1:])
        published = api(APP, "releases/tags/" + tag)["published_at"]
        print("First publication", elapsed(started, published), "s", flush=True)
    elif latest != tag:
        raise SystemExit("Publish the base batch first")
    pending = {name: getattr(args, name.replace("-", "_")) for name in SUPPLEMENTS}
    pending = {name: (run, 0) for name, run in pending.items() if run}
    errors = []
    deadline = time.monotonic() + 4 * 3600
    while pending:
        if time.monotonic() > deadline:
            raise TimeoutError(list(pending))
        for name, (run, attempt) in list(pending.items()):
            try:
                attempt = advance(CLIENT, run, "release-" + name, attempt)
                if attempt is not None:
                    pending[name] = (run, attempt)
                    continue
                publish(run, "--platform", name)
            except (RuntimeError, subprocess.CalledProcessError, TimeoutError) as error:
                print(name, error, flush=True)
                errors.append(name)
            del pending[name]
        if pending:
            time.sleep(20)
    if errors:
        raise SystemExit(f"Retry failed batches: {errors}")
    if all(getattr(args, name.replace("-", "_")) for name in SUPPLEMENTS):
        subprocess.run(["python3", "tools/downloads.py"], check=True)
        if args.base:
            assets = api(APP, "releases/tags/" + tag)["assets"]
            total = elapsed(started, max(asset["updated_at"] for asset in assets))
            print("All assets", total, "s, change from v3.0.16", total - 4801, "s")


if __name__ == "__main__":
    main()
