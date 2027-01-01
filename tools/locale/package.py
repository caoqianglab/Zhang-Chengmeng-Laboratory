"""Build the Simplified Chinese edition from a verified desktop release.

Run python -B tools/locale/package.py dist/ZCL-1.9.0-Windows-x64.zip
or supply the matching Linux .tar.gz. No executable is rebuilt or extracted.
"""
import argparse
import copy
import gzip
import hashlib
import io
from pathlib import Path
import posixpath
import re
import tarfile
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
WIN_EXE = "Zhang Chengmeng's Laboratory.exe"
ZH_EXE = "张橙萌的实验室.exe"
MARKER = "zh-CN.txt"
MANIFEST = "CONTENTS.sha256"
FONT = "ZhuqueFangsong-Regular.ttf"


def additions():
    """Resources beside the launcher, accessible offline outside the runtime."""
    yield MARKER, b"zh-CN\n"
    yield f"fonts/{FONT}", (HERE.parents[1] / "app" / "web" / FONT).read_bytes()


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def relative(path, root):
    """Archive member names always use forward slashes, even on Windows."""
    name = path.removesuffix("/")
    if (name.split("/", 1)[0] != root or "\\" in name or "\n" in name or "\r" in name
            or any(part in {"", ".", ".."} for part in name.split("/"))):
        raise ValueError(f"Invalid release path: {path!r}")
    return name.partition("/")[2]


def manifest(hashes):
    return "".join(f"{hashes[name]}  {name}\n" for name in sorted(hashes)).encode("utf-8")


def windows(source, target, root, dest, docs):
    hashes = {}
    seen = set()
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for old in src.infolist():
            name = relative(old.filename, root)
            if name in seen or name in {ZH_EXE, MARKER}:
                raise ValueError(f"Unexpected duplicate or localized entry: {name}")
            seen.add(name)
            if name == MANIFEST:
                continue
            if name == WIN_EXE:
                name = ZH_EXE
            info = copy.copy(old)
            info.filename = posixpath.join(dest, name) + ("/" if name and old.is_dir() else "")
            if old.is_dir():
                out.writestr(info, b"")
                continue
            digest = hashlib.sha256()
            data = io.BytesIO(docs[name]) if name in docs else src.open(old)
            with data, out.open(info, "w") as writer:
                while chunk := data.read(1024 * 1024):
                    digest.update(chunk)
                    writer.write(chunk)
            hashes[name] = digest.hexdigest()
        if not {ZH_EXE, *docs}.issubset(hashes):
            raise ValueError("Missing Windows executable or guide")
        for name, data in additions():
            if name in seen:
                raise ValueError(f"Duplicate bundle resource: {name}")
            out.writestr(f"{dest}/{name}", data)
            hashes[name] = hashlib.sha256(data).hexdigest()
        out.writestr(f"{dest}/{MANIFEST}", manifest(hashes))
    with zipfile.ZipFile(target) as check:
        if check.read(f"{dest}/{MANIFEST}") != manifest(hashes):
            raise ValueError("Damaged Windows manifest")
        for name, digest in hashes.items():
            with check.open(f"{dest}/{name}") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(f"Damaged Windows file: {name}")


class DigestReader:
    """Compute the manifest while copying each file, with bounded memory."""
    def __init__(self, source):
        self.source = source
        self.digest = hashlib.sha256()

    def read(self, size):
        data = self.source.read(size)
        self.digest.update(data)
        return data


def linux(source, target, root, dest, docs):
    hashes, links, directories, seen = {}, {}, set(), set()
    with (tarfile.open(source, "r:gz") as src, target.open("wb") as raw,
          gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as gz,
          tarfile.open(fileobj=gz, mode="w|") as out):
        for old in src:
            name = relative(old.name, root)
            if name in seen or name == MARKER:
                raise ValueError(f"Unexpected duplicate or localized entry: {name}")
            seen.add(name)
            if name == MANIFEST:
                continue
            info = copy.copy(old)
            # Old PAX path records would override the renamed root for long names.
            info.pax_headers = {k: v for k, v in old.pax_headers.items()
                                if k not in {"path", "linkpath", "size"}}
            info.name = f"{dest}/{name}" if name else dest
            if old.isfile():
                data = io.BytesIO(docs[name]) if name in docs else src.extractfile(old)
                if name in docs:
                    info.size = len(docs[name])
                with data:
                    reader = DigestReader(data)
                    out.addfile(info, reader)
                    hashes[name] = reader.digest.hexdigest()
                continue
            if old.isdir():
                directories.add(name)
            elif old.issym():
                path = posixpath.normpath(posixpath.join(posixpath.dirname(old.name), old.linkname))
                links[name] = relative(path, root)
            elif old.islnk():
                links[name] = relative(old.linkname, root)
                info.linkname = f"{dest}/{links[name]}"
            else:
                raise ValueError(f"Unsupported tar entry: {name}")
            out.addfile(info)
        if not {"ZCL", *docs}.issubset(hashes):
            raise ValueError("Missing Linux launcher, README or guide")
        # The original Linux manifest hashes file contents through symlinks.
        for name, link in links.items():
            chain = {name}
            while link in links:
                if link in chain:
                    raise ValueError(f"Link cycle: {name}")
                chain.add(link)
                link = links[link]
            if link not in directories:
                if link not in hashes:
                    raise ValueError(f"Missing link target: {name}")
                hashes[name] = hashes[link]
        for name, data in additions():
            if name in seen:
                raise ValueError(f"Duplicate bundle resource: {name}")
            info = tarfile.TarInfo(f"{dest}/{name}")
            info.mode, info.size = 0o644, len(data)
            out.addfile(info, io.BytesIO(data))
            hashes[name] = hashlib.sha256(data).hexdigest()
        data = manifest(hashes)
        info = tarfile.TarInfo(f"{dest}/{MANIFEST}")
        info.mode, info.size = 0o644, len(data)
        out.addfile(info, io.BytesIO(data))
        hashes[MANIFEST] = hashlib.sha256(data).hexdigest()
    with tarfile.open(target, "r:gz") as check:
        remaining = set(hashes)
        for info in check:
            name = relative(info.name, dest)
            if info.isfile():
                with check.extractfile(info) as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
                        raise ValueError(f"Damaged Linux file: {name}")
            remaining.discard(name)
        if remaining:
            raise ValueError(f"Incomplete Linux archive: {sorted(remaining)}")


def package(source):
    match = re.fullmatch(r"(ZCL-[\w.-]+-(?:Windows-x64|Linux-(?:x86_64|aarch64)))(\.zip|\.tar\.gz)",
                         source.name)
    if not match or ("-Windows-" in source.name) != source.name.endswith(".zip"):
        raise ValueError("Expected an original ZCL Windows ZIP or Linux tar.gz release")
    root, suffix = match.groups()
    dest = root + "-zh-CN"
    signature = source.with_name(source.name + ".sha256")
    if signature.exists() and signature.read_text("ascii").split()[0] != checksum(source):
        raise ValueError("Source archive checksum mismatch")
    docs = {"Guide.html": (HERE / "Guide.zh-CN.html").read_bytes()}
    if suffix == ".tar.gz":
        docs["README.md"] = (HERE / "README.zh-CN.md").read_bytes()
    with tempfile.TemporaryDirectory(dir=source.parent, prefix="zcl-zh-") as scratch:
        output = Path(scratch) / (dest + suffix)
        builder = windows if suffix == ".zip" else linux
        builder(source, output, root, dest, docs)
        digest = checksum(output)
        sidecar = output.with_name(output.name + ".sha256")
        sidecar.write_text(f"{digest}  {output.name}\n", encoding="ascii", newline="\n")
        for file in (output, sidecar):
            file.replace(source.parent / file.name)
        print("Verified", output.name, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    package(parser.parse_args().archive)
