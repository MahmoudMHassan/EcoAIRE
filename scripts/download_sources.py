"""Fetch the original study files without overwriting existing local copies."""
import argparse
import hashlib
import json
import sys
from http.client import HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parents[1] / "data"


def check(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch: expected {expected}, got {actual}")


def fetch(raw, spec):
    name = spec["file"]
    if not name or Path(name).name != name or name == ".." or not spec["url"].startswith("https://"):
        raise ValueError("Expected a plain filename and HTTPS source URL")
    target = raw / name
    if target.exists():
        check(target, spec["sha256"])
        return "Verified existing"

    request = Request(spec["url"], headers={"User-Agent": "EcoAIRE/1.0 (source verification)"})
    with TemporaryDirectory(dir=raw) as tmp:
        staged = Path(tmp) / name
        with urlopen(request, timeout=30) as response, staged.open("wb") as stream:
            # All four pinned editions are smaller than 1 MiB.
            while chunk := response.read(65536):
                if stream.tell() + len(chunk) > 16 * 1024 * 1024:
                    raise ValueError("Unexpected response larger than 16 MiB")
                stream.write(chunk)
        check(staged, spec["sha256"])
        # Publish only a complete file, without replacing a concurrent download.
        target.hardlink_to(staged)
    return "Downloaded and verified"


def download(raw, manifest):
    raw.mkdir(parents=True, exist_ok=True)
    failed = []
    for spec in manifest.values():
        try:
            status = fetch(raw, spec)
            print(f"{status}: {spec['file']}", flush=True)
        except (OSError, HTTPException, ValueError) as error:
            failed.append(spec["file"])
            print(f"{spec['file']}: {error}\n  Source: {spec['url']}", file=sys.stderr)
    if failed:
        print(f"Source set incomplete. Review existing files or save the original downloads in {raw} "
              "under the listed names, then rerun. No existing files were replaced.", file=sys.stderr)
        return 1
    print(f"All {len(manifest)} source files match the manifest.")
    return 0


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    sys.exit(download(DATA / "raw", manifest))
