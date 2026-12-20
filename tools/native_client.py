"""Assemble the complete native UI and embed the workspace's v2 controller."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY = ROOT / "apps/funclash"
CLIENT = ROOT / "apps/funclash-client"
SOURCE = "bbf44d083b8ea84e4e4a066d8767220cfee9415c"


def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Unexpected source in {path}: {before!r}")
    path.write_text(text.replace(before, after))


def configure_core(destination):
    core = destination / "core"
    shutil.copy(ROOT / "apps/funclash-api/service/src/routing.rs", core / "src")
    if os.environ.get("TARGET") == "checks":
        return
    engine = ROOT / "apps/funroute"
    if not (engine / "Cargo.toml").is_file():
        raise SystemExit("Missing the pinned FunRoute checkout")
    for name, path in (("funroute", engine), ("quinn-proto", engine / "vendor/quinn-proto")):
        replace(
            core / "Cargo.toml",
            name + ' = { git = "https://github.com/farfarfun/funroute", tag = "v1.2.0" }',
            name + " = { path = " + json.dumps(path.as_posix(), ensure_ascii=False) + " }",
        )
    host = subprocess.check_output(["rustc", "-vV"], text=True)
    target = next(line.split()[1] for line in host.splitlines() if line.startswith("host:"))
    subprocess.run(
        ["cargo", "metadata", "--format-version=1", "--filter-platform", target],
        cwd=core,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        check=True,
    )


def share_config_fields(destination):
    for name, first, local, fields, custom, tail in (
        (
            "dns",
            "extension on DnsOverrideKey",
            "_DnsState _patchDns",
            "class _DnsOverrideSpec",
            "class _ProfileDnsOverrideSpec",
            "class _PolicyField",
        ),
        (
            "override",
            "typedef OverrideState",
            "class PatchOverrideTarget",
            "abstract class OverrideField",
            "mixin OverrideQuickEdit",
            "class _OverrideList",
        ),
    ):
        folder = destination / "lib/views/config"
        path = folder / f"{name}.dart"
        source = path.read_text()
        start, local_start, shared_start, custom_start, end = (
            source.index(marker) for marker in (first, local, fields, custom, tail)
        )
        part = f"{name}_fields.dart"
        shutil.copy(CLIENT / "lib/views/config" / part, folder)
        path.write_text(
            source[:start]
            + f"part '{part}';\n\n"
            + source[local_start:shared_start]
            + source[custom_start:end].rstrip()
            + "\n"
        )


def share_provider_list(destination):
    folder = destination / "lib/views/proxies"
    shutil.copy(CLIENT / "lib/views/proxies/provider_list.dart", folder)
    path = folder / "providers.dart"
    source = path.read_text()
    start = source.index("  List<Widget> _buildSection")
    item = source.index("class ProviderItem")
    row = source.index("class ExternalProviderItem")
    tail = source.index("Future<String> _readProviderText")
    path.write_text(
        source[:start].replace("class ProvidersView", "part 'provider_list.dart';\n\nclass ProvidersView")
        + '''  @override
  Widget build(BuildContext context) => ProviderListView(
    providers: ref.watch(providersProvider),
    onUpdate: _updateProviders,
    itemBuilder: (provider) => ProviderItem(
      key: ValueKey(provider.name),
      provider: provider,
    ),
  );
}

'''
        + source[item:row]
        + source[tail:]
    )


def prepare(destination):
    for source in (
        "funclash-api/service/src/routing.rs",
        "funclash-client/pubspec.yaml",
        "funclash/.git",
    ):
        if not (ROOT / "apps" / source).exists():
            raise SystemExit(f"Missing apps/{source}. Initialize the workspace submodules first.")
    if destination.exists():
        raise FileExistsError(destination)
    if subprocess.run(["git", "cat-file", "-e", SOURCE], cwd=ASSEMBLY, check=False).returncode:
        subprocess.run(
            ["git", "fetch", "--no-recurse-submodules", "origin", SOURCE], cwd=ASSEMBLY, check=True
        )
    destination.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / "native.tar"
        subprocess.run(["git", "archive", "-o", archive, SOURCE], cwd=ASSEMBLY, check=True)
        shutil.unpack_archive(archive, destination)

    configure_core(destination)
    replace(
        destination / "test/manager/app_env_manager_test.dart",
        "globalState.appEnv = 'stable';",
        "globalState.appEnv = const String.fromEnvironment('APP_ENV', defaultValue: 'pre');",
    )
    if os.environ.get("NATIVE_RELEASE") == "true":
        replace(
            destination / "android/app/build.gradle.kts",
            '            } else {\n                signingConfig = signingConfigs.getByName("debug")\n'
            '                applicationIdSuffix = ".dev"\n',
            "",
        )
    if os.environ.get("TARGET") == "macos-x64":
        replace(
            destination / "pubspec.yaml",
            "    setup:\n      build_assets: true\n",
            "    setup:\n      build_assets: true\n      macos_arch: amd64\n",
        )
    share_config_fields(destination)
    share_provider_list(destination)
    controller = destination / "controller"
    controller.mkdir()
    for name in ("pubspec.yaml", "pubspec.lock", "build.yaml", "analysis_options.yaml"):
        shutil.copy(CLIENT / name, controller)
    for name in ("assets", "tool", "lib"):
        shutil.copytree(
            CLIENT / name, controller / name, ignore=shutil.ignore_patterns("generated", "intl", "l10n.dart")
        )
    # Keep the two Flutter entry points on the same UI components and wire format.
    for name in (
        "widgets",
        "icons",
        "common/shape.dart",
        "common/string.dart",
        "models/profile.dart",
        "remote/panel_service.dart",
        "views/remote_controls.dart",
        "views/config/rule_list.dart",
        "views/proxies/card.dart",
        "views/proxies/common.dart",
        "views/proxies/list.dart",
        "views/proxies/setting.dart",
        "views/proxies/tab.dart",
        "models/clash_config.dart",
        "common/task.dart",
        "core/method.dart",
        "remote/panel_version.dart",
        "remote/panel_protocol.dart",
        "remote/panel_session.dart",
    ):
        source = CLIENT / "lib" / name
        target = destination / "lib" / name
        if source.is_dir():
            shutil.copytree(source, target, dirs_exist_ok=True)
        else:
            shutil.copy(source, target)

    # intl caches one message catalog per locale across both navigators.
    for native in (destination / "lib/l10n/arb").glob("*.arb"):
        remote = controller / "lib/l10n/arb" / native.name
        local, panel = json.loads(native.read_text()), json.loads(remote.read_text())
        conflicts = [key for key in local.keys() & panel.keys() if local[key] != panel[key]]
        if conflicts:
            raise ValueError(f"Conflicting translations in {native.name}: {conflicts}")
        messages = json.dumps(local | panel, ensure_ascii=False, indent=2) + "\n"
        native.write_text(messages)
        remote.write_text(messages)

    replace(controller / "pubspec.yaml", "name: funclash\n", "name: funclash_controller\n")
    for path in (controller / "lib").rglob("*.dart"):
        text = path.read_text()
        if "package:funclash/" in text:
            path.write_text(text.replace("package:funclash/", "package:funclash_controller/"))
    generate(controller, "--enforce-lockfile")
    replace(
        destination / "pubspec.yaml",
        "\ndependencies:\n",
        "\ndependencies:\n  funclash_controller:\n    path: controller\n",
    )
    version = next(
        line for line in (CLIENT / "pubspec.yaml").read_text().splitlines() if line.startswith("version: ")
    )
    replace(destination / "pubspec.yaml", "version: 1.2.0+2026121701", version)
    for package in ("drift", "drift_dev"):
        replace(destination / "pubspec.yaml", f"  {package}: ^2.35.1", f"  {package}: ^2.36.0")
    overlay = ROOT / "tools/native"
    subprocess.run(
        ["git", "apply", overlay / "integration.patch"],
        cwd=destination,
        check=True,
        env={**os.environ, "GIT_CEILING_DIRECTORIES": str(destination.parent)},
    )
    shutil.copy(overlay / "controller.dart", destination / "lib/views")
    shutil.copy(overlay / "rules.dart", destination / "lib/views/config")
    shutil.copy(overlay / "controller_test.dart", destination / "test")
    generate(destination)


def generate(project, *options):
    flutter = shutil.which("flutter")
    dart = shutil.which("dart")
    subprocess.run([flutter, "pub", "get", *options], cwd=project, check=True)
    subprocess.run([dart, "run", "intl_utils:generate"], cwd=project, check=True)
    subprocess.run([dart, "run", "build_runner", "build"], cwd=project, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "destination",
        type=Path,
        nargs="?",
        default=ROOT / ".run/native",
        help="New Flutter project directory (default: .run/native)",
    )
    prepare(parser.parse_args().destination.resolve())
