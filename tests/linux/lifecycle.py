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
import threading
import time
import urllib.error
import urllib.request

def check(value, label):
    if not value:
        raise AssertionError(label)

def test(root):
    with tempfile.TemporaryDirectory(prefix="ZCL home ") as home:
        user = Path(home)
        data = user / "Desktop use · 研究"
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8",
               "XDG_DATA_HOME": str(data)}
        exe = user / "Symbolic link"
        exe.symlink_to(root / "ZCL")
        def invoke(*args):
            return subprocess.run([exe, *args], cwd=user, env=env, timeout=20,
                                  capture_output=True, text=True)
        check(invoke("--version").stdout.strip() == "1.9.0", "Unexpected version")
        for args in [("--port",), ("--port", "-1"), ("--port", "65536"),
                     ("--port", "bad"), ("--port", "0", "--port", "0"), ("--typo",)]:
            check(invoke(*args).returncode != 0, f"Unexpected accepted arguments {args}")
        with socket.socket() as busy:
            busy.bind(("127.0.0.1", 0))
            busy.listen(1)
            check(invoke("--port", str(busy.getsockname()[1]), "--no-browser").returncode != 0,
                  "Occupied port was accepted")
        env["PYTHONIOENCODING"] = "ascii"
        check(invoke("--install-desktop").returncode == 0, "Desktop installation")
        entry = data / "applications/org.caoqianglab.ZCL.desktop"
        original = entry.read_text(encoding="utf-8")
        check(str(root / "ZCL") in original, "Desktop location")
        # An older copy must preserve a shortcut that points to a newer copy.
        another = original.replace(str(root / "ZCL"), str(user / "New copy/ZCL"))
        entry.write_text(another, encoding="utf-8")
        check(invoke("--remove-desktop").returncode == 0 and entry.read_text(encoding="utf-8") == another,
              "Unrelated installation lost its shortcut")
        check(invoke("--install-desktop").returncode == 0 and entry.read_text(encoding="utf-8") == original,
              "Desktop upgrade")
        check(invoke("--remove-desktop").returncode == 0 and not entry.exists(), "Desktop removal")
        check(invoke("--remove-desktop").returncode == 0, "Repeated desktop removal")
        del env["PYTHONIOENCODING"]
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
                check(list(pool.map(one, range(48))) == ["1.9.0"] * 48, "Concurrent requests")
            # Several browser tabs may fetch scripts at the same instant.
            barrier = threading.Barrier(16, timeout=20)
            def load_asset(asset):
                barrier.wait()
                with client.open(url + "/" + asset, timeout=15) as response:
                    return response.read() == (root / "runtime/_internal/web" / asset).read_bytes()
            with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
                check(all(pool.map(load_asset, ["core.js", "base.css", "model-context.js", "assistant.js"] * 4)),
                      "Concurrent asset delivery")
            check(json.loads(post("methods/agreement_limits", {"text":"45,100,43,100,0.15"}))
                  ["table"][1][1] == "-0.094325758727460912", "Equivalence")
            check(post("report", {"title":"A", "sections":[{"heading":"B","text":"C"}]})
                  .startswith(b"PK"), "Document")
            check(json.loads(post("shutdown", {}))["closed"], "Shutdown")
            check(process.wait(timeout=20) == 0, "Clean exit")
            # Reuse the port immediately, while previous TCP connections are closing.
            port = url.rsplit(":", 1)[1]
            process = subprocess.Popen([exe, "--port", port, "--no-browser"], cwd=user, env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for _ in range(150):
                check(process.poll() is None, "Fixed-port restart failed")
                try:
                    with client.open(url, timeout=5) as response:
                        reopened = response.read().decode()
                    break
                except urllib.error.URLError:
                    time.sleep(.1)
            else:
                raise AssertionError("Fixed-port restart timed out")
            fresh = re.search(r'name="prism" content="([^"]+)"', reopened)[1]
            check(fresh != token, "Restart reused the prior session")
            try:
                post("status", {})
            except urllib.error.HTTPError as exc:
                check(exc.code == 403, "Unexpected stale session response")
                exc.close()
            else:
                raise AssertionError("Restart accepted a stale token")
            token = fresh
            check(json.loads(post("shutdown", {}))["closed"], "Restart shutdown")
            check(process.wait(timeout=20) == 0, "Restart clean exit")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
    print("Desktop ownership, concurrent transfers, export, fixed-port restart and session isolation passed.")

if __name__ == "__main__":
    for cycle in range(3):
        test(Path(sys.argv[1]).resolve(strict=True))
