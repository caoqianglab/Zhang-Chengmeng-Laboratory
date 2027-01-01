"""Exercise the matching Windows build and bundle its checked public resources."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile
from parity import exercise
from smoke import ROOT, check


def main():
    exe = ROOT / "Zhang Chengmeng's Laboratory.exe"
    reference = json.loads((ROOT / "tests/linux/windows_reference.json").read_text("utf-8"))
    cases = json.loads((ROOT / "tests/methods_reference.json").read_text("utf-8"))["methods"]
    with tempfile.TemporaryDirectory(prefix="Windows parity ") as tmp:
        version, _ = exercise([str(exe)], Path(tmp), os.environ.copy(), cases, reference, "Windows build")
    check(version == "1.8.1", "Unexpected release")
    dest = ROOT / "dist"
    dest.mkdir(exist_ok=True)
    folder = f"ZCL-{version}-Windows-x64"
    archive = dest / (folder + ".zip")
    manifest = (ROOT / "platforms/linux/public-files.sha256").read_text("utf-8")
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as out:
        out.write(exe, folder + "/" + exe.name)
        for line in manifest.splitlines():
            digest, name = line.split("  ", 1)
            src = (ROOT / name).resolve()
            check(src.is_relative_to(ROOT) and hashlib.sha256(src.read_bytes()).hexdigest() == digest, name)
            out.write(src, folder + "/" + name)
    with zipfile.ZipFile(archive) as result:
        check(result.testzip() is None and len(result.namelist()) == 1 + len(manifest.splitlines()), "Incomplete Windows archive")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (dest / (archive.name + ".sha256")).write_text(digest + "  " + archive.name + "\n",
                                                     encoding="ascii", newline="\n")
    print("Verified", archive.name, digest)


if __name__ == "__main__":
    main()
