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
from deliver import retryable
queue = {"conclusion": "cancelled", "steps": []}
expired = {"conclusion": "failure", "steps": [
    {"name": "Fetch the pinned engine for packaging", "conclusion": "failure"}]}
assert retryable([queue, expired])
assert not retryable([queue, {"conclusion": "failure", "steps": []}])
assert not retryable([{"conclusion": "cancelled", "steps": [{"name": "Build", "conclusion": "cancelled"}]}])
