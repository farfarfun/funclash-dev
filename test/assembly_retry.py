"""Exercise release retries with no network or access to signing credentials."""

import json
import runpy
import sys
from unittest.mock import patch


def check(conclusion):
    workspace = "a" * 40
    client = "b" * 40
    data = {
        "funclash-dev/commits/master": {"sha": workspace},
        "funclash-client/commits/master": {"sha": client},
        "funclash-client/actions/runs/1": {
            "display_title": f"Native release · {workspace}",
            "path": ".github/workflows/native-build.yaml",
            "event": "workflow_dispatch", "head_branch": "master", "head_sha": client,
            "conclusion": conclusion, "html_url": "https://example.org/1", "run_attempt": 1,
        },
        "funclash-client/actions/secrets": {"secrets": []},
        "funclash-client/actions/runs/1/attempts/2/jobs": {"jobs": [{"status": "in_progress"}]},
    }

    def output(command, **kwargs):
        if command[:3] == ("gh", "auth", "token"):
            return "fixture"
        if command[0] == "git":
            return client if command[-1].endswith("funclash-client") else workspace
        return json.dumps(data[command[-1].removeprefix("repos/farfarfun/")])

    with (patch("sys.argv", ["assemble.py", "retry", "1", "--platform", "release"]),
          patch("subprocess.check_output", output), patch("subprocess.run") as run,
          patch("time.sleep"), patch("urllib.request.build_opener") as opener):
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


check("success")
check("failure")

sys.path.insert(0, "tools")
from deliver import elapsed, report, retryable, wait
queue = {"conclusion": "cancelled", "steps": []}
expired = {"conclusion": "failure", "steps": [
    {"name": "Fetch the pinned engine for packaging", "conclusion": "failure"}]}
assert retryable([queue, expired])
assert not retryable([queue, {"conclusion": "failure", "steps": []}])
assert not retryable([{"conclusion": "cancelled", "steps": [{"name": "Build", "conclusion": "cancelled"}]}])

import assemble


def check_batches():
    workspace = "a" * 40
    client = "b" * 40
    engine = "c" * 40
    runs = []
    data = {
        "funclash-dev/commits/master": {"sha": workspace},
        "funclash-client/commits/master": {"sha": client},
        "funclash-client/actions/secrets": {"secrets": []},
        "funclash-client/actions/runs/1/jobs": {"jobs": [{"status": "in_progress"}]},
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
            for target in ("windows-x64", "macos-arm64", "macos-x64")
        ]
        assert command.call_args.args[0][:4] == ["gh", "secret", "delete", "FUNROUTE_SOURCE_URL"]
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


def check_limit(attempts, expected, failed):
    responses = []
    for attempt in range(1, attempts + 1):
        success = attempt == attempts and not failed
        responses.extend([
            {"status": "completed", "conclusion": "success" if success else "failure",
             "run_attempt": attempt, "html_url": "fixture", "updated_at": end},
            {"jobs": [] if success else [expired]},
        ])
    with (patch("deliver.api", side_effect=responses), patch("subprocess.run") as command):
        try:
            wait("funclash-client", 42, "release-macos-x64")
        except RuntimeError as error:
            assert failed and str(error) == "Review failed run 42"
        else:
            assert not failed
        assert command.call_count == expected
        for call in command.call_args_list:
            assert call.args[0] == ["python3", "tools/assemble.py", "retry", "42", "--platform", "release-macos-x64"]


check_limit(2, 1, False)
check_limit(3, 2, True)
