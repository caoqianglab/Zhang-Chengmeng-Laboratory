"""Check a delivered Linux directory without a Python environment or a network."""
import concurrent.futures
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

def check(value, label):
    if not value:
        raise AssertionError(label)

def test(root):
    with tempfile.TemporaryDirectory(prefix="ZCL home ") as home:
        user = Path(home)
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8",
               "XDG_DATA_HOME": str(user / "Desktop use")}
        exe = user / "Symbolic link"
        exe.symlink_to(root / "ZCL")
        def invoke(*args):
            return subprocess.run([exe, *args], cwd=user, env=env, timeout=20,
                                  capture_output=True, text=True)
        check(invoke("--version").stdout.strip() == "1.6.0", "Unexpected version")
        for args in [("--port",), ("--port", "-1"), ("--port", "65536"),
                     ("--port", "bad"), ("--port", "0", "--port", "0"), ("--typo",)]:
            check(invoke(*args).returncode != 0, f"Unexpected accepted arguments {args}")
        with socket.socket() as busy:
            busy.bind(("127.0.0.1", 0))
            busy.listen(1)
            check(invoke("--port", str(busy.getsockname()[1]), "--no-browser").returncode != 0,
                  "Occupied port was accepted")
        check(invoke("--install-desktop").returncode == 0, "Desktop installation")
        entry = user / "Desktop use/applications/org.caoqianglab.ZCL.desktop"
        check(str(root / "ZCL") in entry.read_text(), "Desktop location")
        check(invoke("--remove-desktop").returncode == 0 and not entry.exists(), "Desktop removal")
        # A synchronous browser command must be able to read the entire
        # workspace while the launcher is still waiting for it to return.
        capture = user / "open-browser"
        capture.write_text("""#!/usr/bin/env python3
import pathlib, sys, urllib.request
url = sys.argv[1]
with urllib.request.urlopen(url, timeout=8) as response:
    if b'name="prism"' not in response.read():
        raise SystemExit(1)
pathlib.Path.home().joinpath("url").write_text(url)
""")
        capture.chmod(0o755)
        env["BROWSER"] = '"' + str(capture) + '" %s'
        process = subprocess.Popen([exe, "--port=0"], cwd=user, env=env, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True)
        try:
            for _ in range(150):
                if (user / "url").exists() and (user / "url").stat().st_size:
                    break
                check(process.poll() is None, "Early exit")
                time.sleep(.1)
            url = (user / "url").read_text()
            check(re.fullmatch(r"http://127\.0\.0\.1:\d+", url), "Loopback URL")
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with client.open(url, timeout=10) as r:
                page = r.read().decode()
            token = re.search(r'name="prism" content="([^"]+)"', page)[1]
            def post(path, obj):
                q = urllib.request.Request(url+"/api/"+path, json.dumps(obj).encode(),
                    {"Origin":url, "X-Prism":token,"Content-Type":"application/json"})
                with client.open(q, timeout=30) as r:
                    return r.read()
            def one(i):
                return json.loads(post("status", {}))["version"]
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                check(list(pool.map(one, range(48))) == ["1.6.0"] * 48, "Concurrent requests")
            check(json.loads(post("methods/agreement_limits", {"text":"45,100,43,100,0.15"}))
                  ["table"][1][1] == "-0.094325758727460912", "Equivalence")
            check(post("report", {"title":"A", "sections":[{"heading":"B","text":"C"}]})
                  .startswith(b"PK"), "Document")
            check(json.loads(post("shutdown", {}))["closed"], "Shutdown")
            check(process.wait(timeout=20) == 0, "Clean exit")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
    print("Clean environment, launch, desktop entry, port handling, concurrency and export passed.")

if __name__ == "__main__":
    for cycle in range(3):
        test(Path(sys.argv[1]).resolve(strict=True))
