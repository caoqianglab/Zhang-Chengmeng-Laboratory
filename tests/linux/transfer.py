"""Verify an encrypted synthetic Windows 1.6.0 project in both directions.

Uses the same Node and Playwright installation as browser.py. The synthetic
example phrase is public in transfer.cjs. These files contain no study data.

python -B tests/linux/transfer.py --archive dist/ZCL-....tar.gz
python -B tests/linux/transfer.py --windows-exe path/to/app.exe --check dist/transfer.json

To regenerate the Windows fixture locally, pass --windows-exe with --record.
The project IDs, salt, IV and timestamps change with every new recording.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from smoke import ROOT, check, serve, test_bundle

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    host = parser.add_mutually_exclusive_group(required=True)
    host.add_argument("--archive", type=Path)
    host.add_argument("--windows-exe", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--record", action="store_true")
    action.add_argument("--check", type=Path)
    args = parser.parse_args()
    if bool(args.windows_exe) != bool(args.record or args.check):
        parser.error("Choose --archive alone or --windows-exe with --record or --check")
    node = shutil.which("node")
    check(node, "Install Node.js and Playwright first")
    fixture = HERE / "windows_transfer.json"
    exchange = ROOT / "dist" / "transfer.json"
    with tempfile.TemporaryDirectory(prefix="ZCL transfer ") as tmp:
        folder = Path(tmp).resolve()
        env = dict(os.environ, XDG_DATA_HOME=str(folder / "user data"))
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        if args.archive:
            command = test_bundle(args.archive.resolve(strict=True), folder, env)
            channel, mode = "chromium", "transfer"
        else:
            exe = args.windows_exe.resolve(strict=True)
            reference = json.loads((HERE / "windows_reference.json").read_text(encoding="utf-8"))
            with exe.open("rb") as stream:
                check(hashlib.file_digest(stream, "sha256").hexdigest() == reference["sha256"],
                      "Windows executable does not match the published test baseline")
            command = [str(exe)]
            channel, mode = "chrome", "record" if args.record else "check"
            if args.check:
                exchange = args.check.resolve(strict=True)
        draft = folder / "project.json"
        with serve(command, folder, env) as (url, _, _, post):
            version = post("status", {})["version"]
            if args.windows_exe:
                check(version == "1.6.0", "Wrong Windows release")
            print("Testing", version, mode, flush=True)
            subprocess.run([node, str(HERE / "transfer.cjs"), url + "/", mode,
                            str(draft if args.record else fixture),
                            str(draft if args.archive else exchange), channel],
                           cwd=folder, env=env, check=True, timeout=120)
        if not args.check:
            target = fixture if args.record else exchange
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(draft, target)
            print("Verified project saved as", target.name)


if __name__ == "__main__":
    main()

