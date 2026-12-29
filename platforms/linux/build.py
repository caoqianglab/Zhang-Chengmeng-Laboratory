"""Build, extract and verify a relocatable Linux release from the shared source tree."""
from importlib import metadata
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXCLUDE = (
    "torch torchvision torchaudio sympy numba jax cupy dask pyarrow sklearn matplotlib "
    "IPython pandas tkinter pytest scipy.datasets scipy.io.tests notebook sphinx"
).split()


def package_notices(root):
    licenses = root / "licenses"
    licenses.mkdir()
    license_file = Path(sysconfig.get_path("stdlib")) / "LICENSE.txt"
    if license_file.is_file():
        shutil.copyfile(license_file, licenses / "Python.txt")
    packages = set()
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if "==" not in line:
            continue
        name, target = line.strip().split("==")
        if metadata.version(name) != target:
            raise RuntimeError(f"Install the pinned {name}=={target} before building.")
        packages.add(name)
    packages.update(("cffi", "pycparser", "et_xmlfile", "typing_extensions",
                     "packaging", "pyinstaller-hooks-contrib"))
    for name in sorted(packages):
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            continue
        for f in dist.files or ():
            if not f.name.upper().startswith(("LICENSE", "COPYING", "NOTICE", "AUTHORS")):
                continue
            if ".." in f.parts or f.is_absolute():
                continue
            path = licenses / (name + "-" + dist.version) / f
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(dist.locate_file(f), path)


def stage(root, scratch):
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir", "--noupx",
        "--name", "zcl-host", "--console", "--distpath", str(scratch / "dist"),
        "--specpath", str(scratch), "--workpath", str(scratch / "work"),
        "--paths", str(ROOT / "app"), "--add-data", f"{ROOT / 'app/web'}:web",
        "--collect-all", "docx", "--copy-metadata", "python-docx",
        "--copy-metadata", "scipy", "--copy-metadata", "numpy",
        *[arg for mod in EXCLUDE for arg in ("--exclude-module", mod)],
        str(HERE / "host.py"),
    ], cwd=ROOT, check=True)
    root.mkdir()
    (scratch / "dist/zcl-host").rename(root / "runtime")
    launcher = root / "ZCL"
    launcher.write_text((HERE / "ZCL").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    launcher.chmod(0o755)
    shutil.copyfile(HERE / "README.md", root / "README.md")
    # On POSIX, python-docx opens headers relative to an actual parts/ directory.
    docx = root / "runtime/_internal/docx"
    for name in ("default-header.xml", "default-footer.xml"):
        if not (docx / "parts" / ".." / "templates" / name).is_file():
            raise RuntimeError("Missing document resources in the frozen application.")
    # Allow-list the same 53 public examples, figures, notices and references as Windows.
    manifest = (HERE / "public-files.sha256").read_text(encoding="utf-8")
    for line in manifest.splitlines():
        digest, name = line.split("  ", 1)
        src = (ROOT / name).resolve()
        if not src.is_relative_to(ROOT) or src != ROOT / name or name.startswith("/"):
            raise ValueError("Invalid asset path.")
        if hashlib.sha256(src.read_bytes()).hexdigest() != digest:
            raise RuntimeError("Public resource differs from the release copy: " + name)
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    shutil.copyfile(ROOT / "app/web/mark.svg", root / "mark.svg")
    package_notices(root)
    rows = []
    for item in sorted(root.rglob("*")):
        if item.is_file():
            with item.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            rows.append(digest + "  " + item.relative_to(root).as_posix())
    (root / "CONTENTS.sha256").write_text("\n".join(rows) + "\n", encoding="utf-8")


def release_info(info):
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mtime = int(os.environ.get("SOURCE_DATE_EPOCH", "0"))
    return info


def main():
    arch = platform.machine()
    if sys.platform != "linux" or arch not in {"x86_64", "aarch64"}:
        raise SystemExit("Build on native x86_64 or aarch64 Linux.")
    version = subprocess.check_output(
        [sys.executable, "-I", "-B", str(HERE / "host.py"), "--version"], text=True).strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+[\w.-]*", version):
        raise SystemExit("Invalid release version.")
    name = f"ZCL-{version}-Linux-{arch}"
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="zcl-", dir=out) as temp:
        scratch = Path(temp)
        bundle = scratch / name
        stage(bundle, scratch)
        archive = scratch / (name + ".tar.gz")
        with tarfile.open(archive, "w:gz", compresslevel=6) as stream:
            stream.add(bundle, arcname=name, filter=release_info)
        with archive.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        signature = archive.with_suffix(".gz.sha256")
        signature.write_text(f"{digest}  {archive.name}\n", encoding="ascii")
        subprocess.run([sys.executable, "-B", str(ROOT / "tests/linux/smoke.py"),
                        "--archive", str(archive)], cwd=ROOT, check=True)
        for f in (archive, signature):
            f.replace(out / f.name)
    print("Verified", name, digest)


if __name__ == "__main__":
    main()
