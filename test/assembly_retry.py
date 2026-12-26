"""Exercise release retries with no network or access to signing credentials."""

import json
import runpy
import sys
import subprocess
from threading import Event
from unittest.mock import patch


def check(conclusion, platform="release", status="in_progress"):
    workspace = "a" * 40
    client = "b" * 40
    data = {
        "funclash-dev/commits/master": {"sha": workspace},
        "funclash-client/commits/master": {"sha": client},
        "funclash-client/actions/runs/1": {
            "display_title": f"Native {platform} · {workspace}",
            "path": ".github/workflows/native-build.yaml",
            "event": "workflow_dispatch", "head_branch": "master", "head_sha": client,
            "conclusion": conclusion, "html_url": "https://example.org/1", "run_attempt": 1,
        },
        "funclash-client/actions/secrets": {"secrets": []},
        "funclash-client/environments/engine-macos/secrets": {"secrets": []},
        "funclash-client/actions/runs/1/attempts/2/jobs": {"jobs": [{"status": status}]},
    }

    def output(command, **kwargs):
        if command[:3] == ("gh", "auth", "token"):
            return "fixture"
        if command[0] == "git":
            return client if command[-1].endswith("funclash-client") else workspace
        return json.dumps(data[command[-1].removeprefix("repos/farfarfun/")])

    with (patch("sys.argv", ["assemble.py", "retry", "1", "--platform", platform]),
          patch("subprocess.check_output", output), patch("subprocess.run") as run,
          patch("time.sleep") as sleep, patch("urllib.request.build_opener") as opener):
        from urllib.error import HTTPError
        url = f"https://codeload.github.com/farfarfun/funroute/legacy.tar.gz/{workspace}?test"
        opener.return_value.open.side_effect = HTTPError("", 302, "", {"Location": url}, None)
        try:
            runpy.run_path("tools/assemble.py", run_name="__main__")
        except SystemExit as error:
            if conclusion == "success":
                assert error.code == "Expected a failed matrix with the reviewed workflow revision"
                run.assert_not_called()
                return
            assert error.code == 0
        commands = [call.args[0][:4] for call in run.call_args_list]
        assert ["gh", "run", "rerun", "1"] in commands
        assert commands[-1] == ["gh", "secret", "delete", "FUNROUTE_SOURCE_URL"]
        sleep.assert_called_once_with(5)


check("success")
check("failure")
check("failure", "release-windows-x64", "queued")

sys.path.insert(0, "tools")
from deliver import elapsed, report, retryable, wait
queue = {"conclusion": "cancelled", "steps": []}
expired = {"conclusion": "failure", "steps": [
    {"name": "Fetch the pinned engine for packaging", "conclusion": "failure"}]}
assert retryable([queue, expired])
assert not retryable([queue, {"conclusion": "failure", "steps": []}])
assert not retryable([{"conclusion": "cancelled", "steps": [{"name": "Build", "conclusion": "cancelled"}]}])
assert not retryable([{**queue, "runner_id": 9}])
assert not retryable([{"conclusion": "failure", "steps": [{"name": "Sign", "conclusion": "failure"}]}])

import assemble


def check_dispatch_visibility():
    from deliver import dispatch
    missing = subprocess.CalledProcessError(1, ["gh", "api"], stderr="gh: Not Found (HTTP 404)")
    secret = {"secrets": [{"name": "fixture"}]}
    results = ['{"secrets":[]}', missing, subprocess.TimeoutExpired(["gh", "api"], 30),
               json.dumps({"status":"completed", "conclusion":"success", "run_attempt":1,
                           "html_url":"fixture", "updated_at":"2026-12-25T00:00:00Z"}),
               '{"jobs":[]}', json.dumps(secret)]
    with (patch("subprocess.check_output", side_effect=results) as reads,
          patch("deliver.output", return_value="https://example.org/42") as submit,
          patch("subprocess.run") as delete, patch("time.sleep") as sleep):
        assert dispatch("funclash", ["fixture"], "submit") == 42
        submit.assert_called_once_with("submit")
        assert [call.args[0] for call in sleep.call_args_list] == [1, 2]
        assert reads.call_count == 6
        delete.assert_called_once_with(["gh", "secret", "delete", "fixture", "-R", "farfarfun/funclash"], check=True)
    denied = subprocess.CalledProcessError(1, ["gh", "api"], stderr="HTTP 403")
    with patch("subprocess.check_output", side_effect=denied) as reads:
        try:
            assemble.api("funclash/actions/runs/42")
        except subprocess.CalledProcessError as error:
            assert error is denied
        else:
            raise AssertionError("Expected permission failure")
        reads.assert_called_once()


check_dispatch_visibility()


def check_batches():
    workspace = "a" * 40
    client = "b" * 40
    engine = "c" * 40
    runs = []
    data = {
        "funclash-dev/commits/master": {"sha": workspace},
        "funclash-client/commits/master": {"sha": client},
        "funclash-client/actions/secrets": {"secrets": []},
        "funclash-client/environments/engine-macos/secrets": {"secrets": []},
        "funclash-client/actions/runs/1/jobs": {"jobs": [
            {"name": f"package ({target})", "status": "in_progress"}
            for target in ("checks", "android-arm64", "linux-x64", "linux-arm64")]},
        "funclash-client/actions/runs/2/jobs": {"jobs": [
            {"name": "package (windows-x64)", "status": "in_progress"}]},
        "funclash-client/actions/runs/3/attempts/1/jobs": {
            "jobs": [{"name": "package (macos-arm64)", "status": "in_progress"}]},
    }

    def output(*args):
        if args[0] == "git":
            return {"HEAD": workspace, "HEAD:apps/funclash-client": client, "HEAD:apps/funroute": engine}[args[-1]]
        assert args[:7] == ("gh", "workflow", "run", "native-build.yaml", "-R", "farfarfun/funclash-client", "--ref")
        assert args[7] == "master"
        runs.append(dict(field.split("=", 1) for field in args[9::2]))
        return f"https://example.org/{len(runs)}"

    url = f"https://codeload.github.com/farfarfun/funroute/legacy.tar.gz/{engine}?test"
    with (patch.object(assemble, "api", data.__getitem__), patch.object(assemble, "output", output),
          patch.object(assemble, "signed_url", return_value=url), patch("time.sleep"),
          patch("subprocess.run") as command):
        assemble.build("release")
        assert runs == [{"workspace": workspace, "platform": "release"}] + [
            {"workspace": workspace, "platform": "release-" + target, "panel": "1"}
            for target in ("windows-x64", "macos-arm64")
        ]
        assert [call.args[0][3] for call in command.call_args_list[-2:]] == ["FUNROUTE_SOURCE_URL", "FUNROUTE_MAC_URL"]
        command.reset_mock()
        data["funclash-client/commits/master"]["sha"] = workspace
        try:
            assemble.build("release")
        except SystemExit as error:
            assert error.code == "Client workflow revision differs"
        else:
            raise AssertionError("Accepted unrelated client revision")
        command.assert_not_called()


check_batches()


def check_checkout_queue():
    def jobs(status):
        return {"jobs": [{"name": "package (windows-x64)", "status": status}]}

    with (patch("assemble.api", side_effect=[{"jobs": []}, jobs("queued"),
                                             jobs("in_progress"), jobs("completed")]) as api,
          patch("time.sleep") as sleep):
        assemble.await_checkout_jobs({3: 1, 4: 1})
        assert sleep.call_count == 2 and api.call_count == 4


check_checkout_queue()


def check_mac_queue():
    queued = {"jobs": [{"name": "package (macos-arm64)", "status": "queued"}]}
    ready = {"jobs": [{"name": "package (macos-arm64)", "status": "in_progress"}]}
    with (patch("assemble.api", side_effect=[queued] * 44 + [ready]),
          patch("time.sleep") as sleep, patch("assemble.signed_url") as renew):
        assemble.await_mac(3, 2, renew)
        assert sleep.call_count == 45 and renew.call_count == 5
    with (patch("assemble.api", return_value={"secrets": []}), patch("subprocess.run") as command,
          patch("assemble.signed_url", side_effect=[
              "https://codeload.github.com/farfarfun/funroute/legacy.tar.gz/abc?fixture",
              "https://example.org/unexpected"])):
        try:
            with assemble.engine_grant("farfarfun/funclash-client", "abc", mac=True) as renew:
                renew()
        except SystemExit as error:
            assert "Unexpected source" in str(error)
        else:
            raise AssertionError("Invalid renewal accepted")
        assert command.call_args.args[0][2:4] == ["delete", "FUNROUTE_MAC_URL"]


check_mac_queue()


start = "2026-12-21T23:59:58Z"
ready = "2026-12-22T00:00:02Z"
end = "2026-12-22T00:00:12Z"
assert elapsed(start, end) == 14
with patch("builtins.print") as log:
    report({"html_url": "fixture", "updated_at": end, "conclusion": "success"}, [{
        "name": "windows", "created_at": start, "started_at": ready, "completed_at": end,
        "conclusion": "success", "steps": [
            {"name": "Attest the final package digests", "started_at": ready, "completed_at": end, "conclusion": "success"},
            {"name": "Sign and check", "started_at": ready, "completed_at": end, "conclusion": "success"},
            {"name": "Check the archive", "conclusion": "skipped"},
        ],
    }])
    log.assert_any_call("windows", "queue=4s execution=10s")
    log.assert_any_call(" ", "Attest the final package digests", 10, "s")
    log.assert_called_with(" ", "Sign and check", 10, "s")
    report({"html_url": "fixture", "updated_at": end, "conclusion": "failure"}, [{
        **queue, "name": "macos", "created_at": start, "started_at": start, "completed_at": end, "runner_id": 0,
    }])
    log.assert_called_with("macos", "queue=14s execution=0s (no runner)")
    report({"html_url": "fixture", "updated_at": end, "conclusion": "success"}, [{
        "name": "collect", "conclusion": "success", "created_at": end, "started_at": start, "completed_at": ready,
    }])
    log.assert_called_with("collect", "reused from previous attempt")


def check_limit(attempts, expected, failed, problem=expired):
    responses = []
    for attempt in range(1, attempts + 1):
        success = attempt == attempts and not failed
        responses.extend([
            {"status": "completed", "conclusion": "success" if success else "failure",
             "run_attempt": attempt, "html_url": "fixture", "updated_at": end},
            {"jobs": [] if success else [problem]},
        ])
    with (patch("deliver.api", side_effect=responses), patch("subprocess.run") as command, patch("time.sleep")):
        try:
            wait("funclash-client", 42, "release-macos-arm64")
        except RuntimeError as error:
            assert failed and str(error) == "Review failed run 42"
        else:
            assert not failed
        assert command.call_count == expected
        for call in command.call_args_list:
            assert call.args[0] == ["python3", "tools/assemble.py", "retry", "42", "--platform", "release-macos-arm64"]


check_limit(2, 1, False)
check_limit(3, 2, True)
check_limit(8, 7, True, queue)


def check_independent_batches():
    from deliver import main
    failed = {"status": "completed", "conclusion": "failure", "run_attempt": 1,
              "html_url": "fixture", "updated_at": end}
    success = {**failed, "conclusion": "success"}
    windows_ready = Event()
    mac = iter([failed, {"jobs": [queue]}, failed, {"status": "queued"},
                {**success, "run_attempt": 2}, {"jobs": []}])

    def api(repo, path):
        if path.startswith("commits/"):
            return {"sha": "fixture"}
        if path == "releases/latest":
            return {"tag_name": "v" + version}
        if path == "actions/runs/1":
            return success
        if path == "actions/runs/1/jobs":
            return {"jobs": []}
        assert path.startswith("actions/runs/2")
        return next(mac)

    def run(command, **kwargs):
        if command[1] == "tools/assemble.py":
            assert windows_ready.wait(5), "macOS blocked publication of Windows"

    import tomllib
    with open("Cargo.toml", "rb") as manifest:
        version = tomllib.load(manifest)["workspace"]["package"]["version"]
    with (patch("sys.argv", ["deliver.py", "--windows-x64", "1", "--macos-arm64", "2"]),
          patch("deliver.api", api), patch("deliver.output", return_value="fixture"),
          patch("deliver.publish", side_effect=lambda *_: windows_ready.set()) as publish,
          patch("subprocess.run", side_effect=run) as command, patch("time.sleep")):
        main()
        assert [call.args for call in publish.call_args_list] == [
            (1, "windows-x64"), (2, "macos-arm64"),
        ]
        assert [call.args[0][1] for call in command.call_args_list] == ["tools/assemble.py", "tools/downloads.py"]


check_independent_batches()


def check_parallel_signing():
    from deliver import main
    import tomllib
    with open("Cargo.toml", "rb") as manifest:
        tag = "v" + tomllib.load(manifest)["workspace"]["package"]["version"]
    signing, published = Event(), Event()
    mac = "FUNCLASH_MACOS_URL"
    win = "FUNCLASH_WINDOWS_URL"
    data = {"commits/" + tag: {"sha": "fixture"}, "releases/latest": {"tag_name": tag}}

    def wait(repo, run, platform):
        if run == 1:
            assert signing.wait(5)

    def dispatch(repo, secrets, *command):
        batch = command[-1]
        assert secrets == [mac if batch == "macos-arm64" else win]
        if repo == "funclash":
            if batch == "macos-arm64":
                signing.set()
                assert published.wait(5), "macOS signing blocked Windows"
                raise RuntimeError("signing failed")
            published.set()
        return 42

    with (patch("sys.argv", ["deliver.py", "--windows-x64", "1", "--macos-arm64", "2"]),
          patch("deliver.api", side_effect=lambda repo, path: data[path]),
          patch("deliver.output", return_value="fixture"), patch("deliver.wait", wait),
          patch("deliver.dispatch", dispatch), patch("subprocess.run") as command):
        try:
            main()
        except SystemExit as error:
            assert str(error) == "Retry failed batches: ['macos-arm64']"
        else:
            raise AssertionError("Expected a failed macOS batch")
        command.assert_not_called()

    from deliver import dispatch as transfer
    both = {"secrets": [{"name": win}, {"name": mac}]}
    with (patch("deliver.api", side_effect=[{"secrets": [{"name": win}]}, both]),
          patch("deliver.output", return_value="https://example.org/42"),
          patch("deliver.wait", side_effect=TimeoutError), patch("subprocess.run") as delete):
        try:
            transfer("funclash", [mac], "submit")
        except TimeoutError:
            pass
        delete.assert_called_once_with(["gh", "secret", "delete", mac, "-R", "farfarfun/funclash"], check=True)


check_parallel_signing()
