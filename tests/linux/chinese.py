"""Check the Chinese launch default, local APIs and browser workflows."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from smoke import CLIENT, ROOT, WEB, check, serve, fixtures


def launch(archive, folder, env):
    if archive is None:
        return [sys.executable, "-B", str(ROOT / "platforms/linux/host.py"), "--zh"]
    if archive.name.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            z.extractall(folder)
        root = folder / archive.stem
        exe = root / "张橙萌的实验室.exe"
    else:
        with tarfile.open(archive) as z:
            z.extractall(folder, filter="data")
        root = folder / archive.name[:-7]
        exe = root / "ZCL"
        for row in (root / "CONTENTS.sha256").read_text("utf-8").splitlines():
            digest, path = row.split("  ", 1)
            with (root / path).open("rb") as item:
                check(hashlib.file_digest(item, "sha256").hexdigest() == digest, path)
        for option in ("--install-desktop", "--remove-desktop"):
            subprocess.run([str(exe), option], cwd=folder, env=env, check=True)
            item = Path(env["XDG_DATA_HOME"]) / "applications/org.caoqianglab.ZCL.zh.desktop"
            if option == "--install-desktop":
                check("Name=张橙萌的实验室" in item.read_text("utf-8"), "Wrong desktop name")
            else:
                check(not item.exists(), "Desktop entry not removed")
    check("张橙萌" in (root / "Guide.html").read_text("utf-8"), "Guide")
    check((root / "zh-CN.txt").exists(), "Language marker")
    return [str(exe)]


def test(command, folder, env, browser):
    cases = json.loads((ROOT / "tests/methods_reference.json").read_text("utf8"))["methods"]
    with serve(command, folder, env) as (url, token, page, post):
        check('lang="zh-CN"' in page and "张橙萌（原名张澄悦）" in page, "Chinese entry point")
        for path in (WEB / 'zh').iterdir():
            if path.suffix == '.js':
                with CLIENT.open(url + "/" + path.name) as res:
                    check(res.read() == path.read_bytes(), path.name)
        check('跨性别' in post('status', {}, zh=True)['system'], "Chinese assistant")
        check('请' in post("model", {"approved": False}, expected=400, zh=True)["error"], "Consent")
        check("检索" in post("library/search", {}, expected=400, zh=True)["error"], "Search validation")
        bib = {"text": "Title,Year\nStudy results · 研究,2024\n", "format": "csv"}
        check(post("library/import", bib, zh=True)["records"][0]["title"] == "Study results · 研究", "Title")
        if browser:
            book, _ = fixtures()
            estimate = post("quant/analyze", {"name": "in.xlsx", "b64": book, "spec": {"outcome": "value"}}, zh=True)
            check(estimate['points'][0][1] == 2.5, "Mean")
        for key, case in cases.items():
            path = 'methods/' + key
            original = post(path, case["inputs"])
            translated = post(path, case["inputs"], zh=True)
            row = case["row"]
            col = original["table"][0].index(case["field"])
            check(translated["table"][row][col] == original["table"][row][col], key)
            check(translated["table"][0] != original["table"][0] or translated != original, key + " untranslated")
        print("PASS Chinese resources, local API and 40 paired methods checkpoints", flush=True)
        if browser:
            for suite in ("chinese", "model-memory", "toolkit"):
                subprocess.run(["node", str(ROOT / f"tests/{suite}.cjs"), url + "/"],
                               cwd=folder, env=env, check=True, timeout=180)
            with zipfile.ZipFile(folder / "validation/toolkit.docx") as doc:
                check(doc.testzip() is None, "DOCX archive")
                body = doc.read("word/document.xml").decode()
                check(body.count("<w:tbl>") == 40 and "张澄悦" not in body, "Tables or footer")
                check("张橙萌的实验室" in doc.read("word/header1.xml").decode(), "Report heading")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--no-browser-tests", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="zcl 中文 ") as tmp:
        folder = Path(tmp).resolve()
        (folder / "validation").mkdir()
        env = {k: v for k, v in os.environ.items() if not k.upper().endswith(("_KEY", "_TOKEN", "_SECRET"))}
        env.setdefault("CHANNEL", "chromium")
        env.update(ZCL_CHINESE="1", XDG_DATA_HOME=str(folder / "menu"), PYTHONUTF8="1")
        test(launch(args.archive, folder, env), folder, env, not args.no_browser_tests)
