import os
import shutil
import stat
import tarfile
import tempfile
import zipfile
import zlib
from pathlib import Path


class BadArchive(Exception):
    pass


def entries(f):
    """Yield (name, is_dir, mode, open) for each entry; raise BadArchive on links and specials."""
    if f.read(4)[:2] == b"PK":
        z = zipfile.ZipFile(f)
        for i in z.infolist():
            kind = stat.S_IFMT(i.external_attr >> 16)
            if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise BadArchive(f"not a regular file: {i.filename}")
            yield i.orig_filename, i.is_dir(), i.external_attr >> 16, lambda i=i: z.open(i)
    else:
        f.seek(0)
        t = tarfile.open(fileobj=f, mode="r:*")
        for i in t:
            if not (i.isreg() or i.isdir()):
                raise BadArchive(f"not a regular file: {i.name}")
            yield i.name, i.isdir(), i.mode, lambda i=i: t.extractfile(i)


def unpack(archive, dest, *, max_files=1000, max_bytes=50_000_000):
    dest = Path(dest)
    parent = dest.resolve().parent
    made = [p for p in [dest.resolve(), *dest.resolve().parents] if not p.exists()]
    parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".unpack-", dir=parent))
    placed, ok = [], False
    try:
        files, dirs, left = {}, set(), max_bytes
        with open(archive, "rb") as f:
            for n, (name, is_dir, mode, opener) in enumerate(entries(f)):
                if n >= max_files:
                    raise BadArchive("too many entries")
                parts = [p for p in name.split("/") if p not in ("", ".")]
                if name.startswith("/") or ".." in parts or "\\" in name or "\0" in name:
                    raise BadArchive(f"unsafe path {name!r}")
                rel = "/".join(parts)
                if not rel and is_dir:
                    continue
                if not rel or rel in files or (not is_dir and (stage / rel).exists()):
                    raise BadArchive(f"duplicate entry {name!r}")
                (stage / rel if is_dir else (stage / rel).parent).mkdir(parents=True, exist_ok=True)
                if is_dir:
                    dirs.add(rel)
                    continue
                with opener() as src, open(stage / rel, "xb") as out:
                    while chunk := src.read(65536):
                        left -= len(chunk)
                        if left < 0:
                            raise BadArchive("too much data")
                        out.write(chunk)
                os.chmod(stage / rel, (mode & 0o777 or 0o644) | 0o600)
                files[rel] = True
        for rel in [*files, *dirs]:
            cur = dest
            for part in rel.split("/"):
                cur = cur / part
                if cur.is_symlink():
                    raise BadArchive(f"link in the way: {rel}")
            if rel in files and cur.exists():
                raise BadArchive(f"already exists: {rel}")
        for d in sorted({p for p in stage.rglob("*") if p.is_dir()}):
            t = dest / d.relative_to(stage)
            if not t.exists():
                t.mkdir(parents=True)
                placed.append(t)
        dest.mkdir(exist_ok=True)
        for rel in files:
            os.link(stage / rel, dest / rel)
            placed.append(dest / rel)
        ok = True
        return sorted(files)
    except (zipfile.BadZipFile, tarfile.TarError, EOFError, OSError, zlib.error, ValueError, RuntimeError,
            NotImplementedError) as e:
        raise BadArchive(str(e)) from e
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        if not ok:
            for p in reversed(placed):
                p.rmdir() if p.is_dir() else p.unlink()
            for p in made:
                if p.is_dir() and not any(p.iterdir()):
                    p.rmdir()
