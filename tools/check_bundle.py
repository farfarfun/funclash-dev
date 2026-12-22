"""Reject source, symbol and credential files before publishing native bundles."""

from io import BytesIO
from pathlib import Path, PurePosixPath
import gzip
import sys
import tarfile
import zipfile

BLOCKED = {
    ".rs", ".dart", ".kt", ".java", ".swift", ".cpp", ".c", ".h", ".m", ".mm",
    ".pdb", ".debug", ".dwarf", ".symbols", ".map", ".rlib",
    ".jks", ".keystore", ".p12", ".pfx", ".key", ".mobileprovision",
}
PRIVATE = {".git", ".env", "local.properties", "key.properties", "id_rsa", "id_ed25519"}


def inspect(name, read):
    path = PurePosixPath(name.replace("\\", "/").lower())
    if (path.is_absolute() or ".." in path.parts or path.suffix in BLOCKED or PRIVATE.intersection(path.parts)
            or any(part.endswith(".dsym") for part in path.parts)):
        raise SystemExit(f"Unexpected source, symbol or credential file ({path.suffix})")
    if path.suffix == ".zip":
        check_zip(BytesIO(read()), require_notices=path.name == "panel.zip")
    if path.suffix == ".pem" and b"PRIVATE KEY-----" in read():
        raise SystemExit("Unexpected private key")
    if path.parent.name in {"assets", "flutter_assets"} and path.name in {"notices", "notices.z"}:
        content = read()
        if path.name == "notices.z":
            content = gzip.decompress(content)
        if b"copyright" not in content.lower():
            raise SystemExit("Invalid Flutter third-party notices")
        return True
    return False


def check_zip(source, require_notices=True):
    notices = False
    with zipfile.ZipFile(source) as archive:
        for entry in archive.infolist():
            notices |= inspect(entry.filename, lambda: archive.read(entry))
    if require_notices and not notices:
        raise SystemExit("Missing Flutter third-party notices")


def check(path):
    notices = False
    if path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            for entry in archive:
                if entry.isfile():
                    notices |= inspect(entry.name, lambda: archive.extractfile(entry).read())
    elif path.suffix == ".app" and path.is_file():
        with zipfile.ZipFile(path) as archive:
            if sorted(archive.namelist()) != ["entry-default.hap", "pac.json", "pack.info"]:
                raise SystemExit("Unexpected HarmonyOS bundle contents")
            check_zip(BytesIO(archive.read("entry-default.hap")))
        notices = True
    elif path.suffix in {".zip", ".apk", ".hap"}:
        check_zip(path)
        notices = True
    elif path.is_dir():
        for entry in path.rglob("*"):
            if entry.is_file() and not entry.is_symlink():
                notices |= inspect(entry.relative_to(path).as_posix(), entry.read_bytes)
    else:
        raise SystemExit("Unknown package format")
    if not notices:
        raise SystemExit("Missing Flutter third-party notices")
    print(f"Checked package contents of {path.name}")


if __name__ == "__main__":
    for example in ["src/lib.rs", "app.dSYM/Contents/info", "assets/panel.js.map", "release.jks"]:
        try:
            inspect(example, bytes)
        except SystemExit:
            continue
        raise AssertionError(example)
    assert inspect("flutter_assets/NOTICES.Z", lambda: gzip.compress(b"Copyright fixture"))
    assert not inspect("other/NOTICES", bytes)
    for filename in sys.argv[1:]:
        check(Path(filename))
