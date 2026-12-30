"""Exercise the Linux release over loopback, including all exported analysis families."""
import argparse
import base64
from contextlib import contextmanager
import io
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "app" / "web"
CLIENT = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def fixtures():
    import openpyxl
    from pypdf import PdfWriter

    spreadsheet = openpyxl.Workbook()
    spreadsheet.active.append(["site", "value"])
    for number in range(6):
        spreadsheet.active.append(["α", number])
    book = io.BytesIO()
    spreadsheet.save(book)
    writer = PdfWriter()
    writer.add_metadata({"/Title": "Synthetic pages"})
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    page = writer.add_blank_page(width=220, height=180)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                             NameObject("/BaseFont"): NameObject("/Helvetica"),
                             NameObject("/Subtype"): NameObject("/Type1")})
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F"): font})})
    text = DecodedStreamObject()
    text.set_data(b"BT /F 12 Tf 20 80 Td (Synthetic source) Tj ET")
    page[NameObject("/Contents")] = text
    pdf = io.BytesIO()
    writer.write(pdf)
    return (base64.b64encode(b.getvalue()).decode("ascii") for b in (book, pdf))


@contextmanager
def serve(command, folder, env):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    process = subprocess.Popen(
        [*command, "--no-browser", "--port", str(port), *(["--dev"] if os.environ.get("ZCL_TEST_TRACE") == "1" else [])], cwd=folder, env=env)
    try:
        deadline = time.monotonic() + 60
        while process.poll() is None:
            try:
                with CLIENT.open(url, timeout=2) as response:
                    page = response.read().decode("utf-8")
                    check("no-store" in response.headers.get("Cache-Control", ""),
                          "cache policy missing")
                break
            except (urllib.error.URLError, OSError):
                if time.monotonic() >= deadline:
                    raise RuntimeError("Timed out starting the local server")
                time.sleep(0.15)
        else:
            raise RuntimeError(f"Workspace exited with status {process.returncode}")
        token = re.search(r'<meta name="prism" content="([^"]+)">', page).group(1)

        def post(path, data, *, origin=url, secret=token, expected=200, zh=False):
            req = urllib.request.Request(url + "/api/" + path, json.dumps(data).encode(), {
                "Content-Type": "application/json", "X-Prism": secret, "Origin": origin, **({"X-ZCL-Language": "zh-CN"} if zh else {})})
            try:
                res = CLIENT.open(req, timeout=60)
            except urllib.error.HTTPError as exc:
                res = exc
            with res:
                raw = res.read()
                check(res.code == expected, f"{path}: HTTP {res.code}, {raw[:200]!r}")
                return raw if path == "report" else json.loads(raw)

        yield url, token, page, post
        check(post("shutdown", {})["closed"], "Shutdown rejected")
        check(process.wait(timeout=15) == 0, "Abnormal shutdown")
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=15)


def smoke(command, folder, env, version):
    with serve(command, folder, env) as (url, token, page, post):
        expected = (WEB / "index.html").read_text("utf-8")
        expected = expected.replace("__TOKEN__", token).replace("__VERSION__", version)
        check(page.replace("\r\n", "\n") == expected, "Entry page differs from the shared interface")
        for f in sorted(WEB.iterdir()):
            if f.is_file() and f.name != "index.html" and not f.name.startswith("."):
                with CLIENT.open(url + "/" + f.name, timeout=10) as res:
                    check(res.read() == f.read_bytes(), "Asset differs: " + f.name)
        post("status", {}, origin="https://invalid.example", expected=403)
        post("status", {}, secret="stale", expected=403)
        post("model", {"provider": "openai", "approved": False}, expected=400)
        check(post("status", {})["version"] == version, "Wrong application version")
        rows = post("library/import", {"text": "Title,Year\nExample,2024\n", "format": "csv"})
        check(rows["records"][0]["title"] == "Example", "Reference import failed")
        book, pdf = fixtures()
        doc = post("library/pdf", {"file": pdf})
        check(doc["pages"] == 1 and doc["passages"][0]["text"] == "Synthetic source", "PDF extraction failed")
        profile = post("quant/profile", {"text": "site,value\n中心,0\né,\n中心,2.1e-2"})
        check(profile["fields"][1]["missing"] == 1 and profile["n"] == 3, "CSV profile failed")
        estimate = post("quant/analyze", {"name": "in.xlsx", "b64": book, "spec": {"outcome": "value"}})
        check(math.isclose(estimate["points"][0][1], 2.5), "Unexpected workbook mean")
        power = post("methods/power", dict(effect=.5, alpha=.05, power=.8, type="paired", loss=.2))
        check(power["table"][2][1] == 34, "Unexpected paired design sample size")
        common = dict(population="Eligible respondents", period="Survey year",
                      source="Synthetic table", weighting="Survey weights", cleared=True)
        demand = post("demand", dict(common, exclusive=True, comparable=True, precision=0,
            basis="both", items=[dict(label="Care", unmet="48", receipt=["31", "1"], demand="80"),
                                 dict(label="Follow-up", unmet="30", receipt=["5"], demand="35")]))
        check(demand["comparison"]["order"] == "reversed", "Unexpected demand comparison")
        paired = post("paired", dict(common, paired=True, distinct=True, mode="percent",
            precision="exact", barrier="Barrier", contact="Appointment",
            groups=[dict(label="First", u="30", r="40", h="10"),
                    dict(label="Second", u="20", r="15", h="8")]))
        check(paired["comparisons"]["either"]["range"]["sign"] == "negative",
              "Unexpected paired comparison")
        raw = post("report", {"title": "研究 · Access", "sections": [
            {"heading": "Survey", "text": "Scope", "rows": [["Week", "n"], [1, 42]]}]})
        with zipfile.ZipFile(io.BytesIO(raw)) as docx:
            check(docx.testzip() is None and "研究" in docx.read("word/document.xml").decode(),
                  "DOCX export failed")
    with serve(command, folder, env) as (_, new, _, post):
        check(new != token, "Session token was reused")
        post("status", {}, secret=token, expected=403)
        check(post("status", {})["version"] == version, "Relaunch failed")
    print("Passed interface, access controls, imports, estimates, DOCX, shutdown and restart.")


def test_bundle(archive, folder, env):
    checksum = archive.with_suffix(archive.suffix + ".sha256")
    if checksum.is_file():
        with archive.open("rb") as file:
            import hashlib
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        check(digest == checksum.read_text().split()[0], "Archive digest mismatch")
    unpack = folder / "Extracted with spaces · 工作区"
    unpack.mkdir()
    with tarfile.open(archive, "r:gz") as stream:
        stream.extractall(unpack, filter="data")
    roots = list(unpack.iterdir())
    check(len(roots) == 1, "Archive must contain one directory")
    bundle = roots[0]
    command = [str(bundle / "ZCL")]
    import hashlib
    rows = (bundle / "CONTENTS.sha256").read_text(encoding="utf-8").splitlines()
    recorded = {}
    for row in rows:
        ref, name = row.split("  ", 1)
        item = bundle / name
        check(item.resolve().is_relative_to(bundle) and item.is_file(), "Bad file: " + name)
        with item.open("rb") as stream:
            check(hashlib.file_digest(stream, "sha256").hexdigest() == ref, "Damaged file: " + name)
        recorded[name] = ref
    check(set(recorded) == {f.relative_to(bundle).as_posix() for f in bundle.rglob("*")
                            if f.is_file() and f.name != "CONTENTS.sha256"}, "Incomplete manifest")
    for row in (ROOT / "platforms/linux/public-files.sha256").read_text().splitlines():
        ref, name = row.split("  ", 1)
        check(recorded.get(name) == ref, "Windows example or resource differs: " + name)
    check(os.access(command[0], os.X_OK), "Launcher is not executable")
    check((bundle / "runtime/zcl-host").is_file(), "Private runtime missing")
    check(all(p.resolve().is_relative_to(bundle) and p.exists()
              for p in bundle.rglob("*") if p.is_symlink()), "Broken link in distribution")
    desktop = Path(env["XDG_DATA_HOME"]) / "applications/org.caoqianglab.ZCL.desktop"
    for flag in ("--install-desktop", "--remove-desktop"):
        subprocess.run(command + [flag], cwd=folder, env=env, check=True, timeout=60)
        if flag == "--install-desktop":
            check(f'Exec="{command[0]}"' in desktop.read_text(encoding="utf-8"), "Desktop path")
        else:
            check(not desktop.exists(), "Desktop cleanup failed")
    return command


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, help="Test a built release. Omit for a source run.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="zcl test ") as tmp:
        folder = Path(tmp).resolve()
        env = dict(os.environ, XDG_DATA_HOME=str(folder / "user data"))
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        if args.archive:
            command = test_bundle(args.archive.resolve(), folder, env)
        else:
            command = [sys.executable, "-I", "-B", str(ROOT / "platforms/linux/host.py")]
        version = subprocess.check_output(command + ["--version"], cwd=folder, env=env,
                                          timeout=60, text=True).strip()
        check(version and "__" not in version, "Empty release name")
        smoke(command, folder, env, version)


if __name__ == "__main__":
    main()
