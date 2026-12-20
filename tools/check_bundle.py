"""Reject source, symbol and credential files before publishing native bundles."""

from io import BytesIO
from pathlib import Path, PurePosixPath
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
    if (path.suffix in BLOCKED or PRIVATE.intersection(path.parts)
            or any(part.endswith(".dsym") for part in path.parts)):
        raise SystemExit(f"Unexpected source, symbol or credential file ({path.suffix})")
    if path.suffix == ".zip":
        check_zip(BytesIO(read()))
    if path.suffix == ".pem" and b"PRIVATE KEY-----" in read():
        raise SystemExit("Unexpected private key")


def check_zip(source):
    with zipfile.ZipFile(source) as archive:
        for entry in archive.infolist():
            inspect(entry.filename, lambda: archive.read(entry))


def check(path):
    if path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            for entry in archive:
                if entry.isfile():
                    inspect(entry.name, lambda: archive.extractfile(entry).read())
    elif path.suffix in {".zip", ".apk"}:
        check_zip(path)
    elif path.is_dir():
        for entry in path.rglob("*"):
            if entry.is_file() and not entry.is_symlink():
                inspect(entry.relative_to(path).as_posix(), entry.read_bytes)
    else:
        raise SystemExit("Unknown package format")
    print(f"Checked package contents of {path.name}")


if __name__ == "__main__":
    for example in ["src/lib.rs", "app.dSYM/Contents/info", "assets/panel.js.map", "release.jks"]:
        try:
            inspect(example, bytes)
        except SystemExit:
            continue
        raise AssertionError(example)
    for filename in sys.argv[1:]:
        check(Path(filename))
