"""Synthetic browser regressions for the unpacked Linux distribution.

From the repository root with Python 3.11+, Node 22 and the full Chromium build:

    npm install --no-save --package-lock=false playwright@1.58.2
    npx playwright install --with-deps chromium
    python -B tests/linux/browser.py --archive dist/*.tar.gz

Omit --archive to exercise the source tree with the same tests. No remote model,
literature, or human research data are needed. Artifacts stay in a temporary folder.
"""
import argparse
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from smoke import ROOT, check, serve, test_bundle

# Explicit allow-list. Other legacy suites may load published survey fixtures,
# start their own source host or depend on a particular workstation.
SUITES = (
    "workflow", "paired", "demand", "toolkit", "model-memory", "memory-121",
    "provenance-121", "review-state", "guide", "voices.spec", "analytics-patch",
)


def verify_exports(output):
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    for name in ("practice", "community", "toolkit"):
        with zipfile.ZipFile(output / (name + ".docx")) as archive:
            check(archive.testzip() is None, "Corrupt " + name + " export")
            root = ET.fromstring(archive.read("word/document.xml"))
            words = " ".join(node.text or "" for node in root.findall(".//w:t", ns))
            check("unit_test_nonsecret" not in words, "A test credential reached the report")
            if name == "community":
                check("Synthetic planning" in words, "Community text missing")
            if name == "toolkit":
                check(len(root.findall(".//w:tbl", ns)) >= 40, "Missing methods tables")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Built Linux .tar.gz")
    parser.add_argument("--channel", choices=("chromium", "chrome"), default="chromium")
    args = parser.parse_args()
    node = shutil.which("node")
    check(node, "Install Node.js and Playwright before running the browser checks")
    with tempfile.TemporaryDirectory(prefix="zcl browser ") as tmp, socket.socket() as guard:
        folder = Path(tmp).resolve()
        output = folder / "validation"
        output.mkdir()
        (folder / "examples").mkdir()
        for fixture in ("synthetic-effects.csv", "synthetic-paired.csv"):
            shutil.copyfile(ROOT / "examples" / fixture, folder / "examples" / fixture)

        # Do not inherit model credentials. The fixture service binds to loopback.
        # Any accidental remote urllib call from the host encounters a closed port.
        allowed = {"PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "TEMP", "TMP",
                   "NODE_PATH", "PLAYWRIGHT_BROWSERS_PATH", "XDG_CACHE_HOME",
                   "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "USERPROFILE",
                   "APPDATA", "LOCALAPPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)"}
        env = {k: v for k, v in os.environ.items() if k.upper() in allowed}
        guard.bind(("127.0.0.1", 0))
        proxy = f"http://127.0.0.1:{guard.getsockname()[1]}"
        env.update(CHANNEL=args.channel, VOICES_BROWSER=args.channel,
                   TEST_OUTPUT=str(output), XDG_DATA_HOME=str(folder / "user data"),
                   http_proxy=proxy, https_proxy=proxy, no_proxy="127.0.0.1,localhost")
        if args.archive:
            command = test_bundle(args.archive.resolve(), folder, env)
        else:
            command = [sys.executable, "-I", "-B", str(ROOT / "platforms/linux/host.py")]
        with serve(command, folder, env) as (url, _, _, post):
            print("Testing", post("status", {})["version"], args.channel, flush=True)
            for name in SUITES:
                print("Running", name, flush=True)
                script = ROOT / "tests" / (name + ".cjs")
                subprocess.run([node, str(script), url + "/"], cwd=folder,
                               env=env, check=True, timeout=240)
            verify_exports(output)
    print(f"Passed {len(SUITES)} synthetic browser suites and 3 Word export checks.")


if __name__ == "__main__":
    main()

