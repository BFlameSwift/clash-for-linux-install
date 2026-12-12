#!/usr/bin/env python3
"""Private SQLite snapshots, guarded restores and one-time storage upgrade."""
from __future__ import annotations

import argparse
from contextlib import closing
import datetime as dt
import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile

from store import MINUTE_SQL


def reader(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=15)


def validate(db: sqlite3.Connection) -> None:
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise RuntimeError("SQLite integrity check failed")
    for table in ("traffic_minute", "sample_minute", "collector_meta", "live_identity",
                  "connection_state"):
        db.execute(f"SELECT 1 FROM {table} LIMIT 1")


def digest(path: Path) -> bytes:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.digest()


def restore(archive: Path, output: Path) -> None:
    """Publish a complete validated database only to a new destination."""
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / "restored.db"
        with gzip.open(archive, "rb") as src, candidate.open("xb") as dst:
            os.fchmod(dst.fileno(), 0o600)
            shutil.copyfileobj(src, dst)
            dst.flush()
            os.fsync(dst.fileno())
        with closing(reader(candidate)) as db:
            validate(db)
        if any(Path(str(output) + part).exists() for part in ("-wal", "-shm", "-journal")):
            raise FileExistsError("destination has sidecar files")
        os.link(candidate, output)


def snapshot(path: Path, *, daily: bool = True) -> Path:
    root = path.parent / "snapshots"
    root.mkdir(exist_ok=True, mode=0o700)
    if root.is_symlink() or root.stat().st_uid != os.getuid():
        raise RuntimeError("unexpected snapshot directory owner or symlink")
    root.chmod(0o700)
    now = dt.datetime.now(dt.timezone.utc)
    if daily:
        now = now.astimezone()
    name = now.strftime("daily-%Y%m%d.sqlite3.gz" if daily else
                        "before-upgrade-%Y%m%dT%H%M%S%fZ.sqlite3.gz")
    target = root / name
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        raw, packed, check = (Path(tmp) / n for n in ("raw.db", "copy.gz", "check.db"))
        with closing(reader(path)) as src, closing(sqlite3.connect(raw)) as dst:
            src.backup(dst)
            dst.execute("PRAGMA journal_mode=DELETE")
            validate(dst)
        with raw.open("rb") as src, packed.open("xb") as fd:
            os.fchmod(fd.fileno(), 0o600)
            with gzip.GzipFile(filename="", mode="wb", fileobj=fd, compresslevel=5) as out:
                shutil.copyfileobj(src, out)
            fd.flush()
            os.fsync(fd.fileno())
        restore(packed, check)
        if digest(raw) != digest(check):
            raise RuntimeError("snapshot round trip mismatch")
        os.replace(packed, target)
        dirfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dirfd)
        finally:
            os.close(dirfd)
    if daily:
        # Only rotate this tool's numbered daily copies, never upgrade snapshots.
        copies = sorted(f for f in root.iterdir() if f.is_file() and not f.is_symlink()
                        and re.fullmatch(r"daily-\d{8}\.sqlite3\.gz", f.name))
        for old in copies[:-14]:
            old.unlink()
    return target


def migrate(path: Path) -> bool:
    """Repack an existing minute table without changing identity or byte counts."""
    with closing(reader(path)) as db:
        validate(db)
        sql = db.execute("SELECT sql FROM sqlite_master WHERE name='traffic_minute'").fetchone()[0]
        if "WITHOUT ROWID" in sql.upper():
            return False
    snapshot(path, daily=False)
    with closing(sqlite3.connect(path, timeout=20)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            objects = db.execute(
                "SELECT name FROM sqlite_master WHERE tbl_name='traffic_minute' "
                "AND type IN ('trigger','index') AND sql IS NOT NULL"
            ).fetchall()
            if any(name != "idx_traffic_minute_bucket" for name, in objects):
                raise RuntimeError("unrecognized minute index or trigger")
            db.execute(MINUTE_SQL.replace("IF NOT EXISTS traffic_minute", "minute_upgrade"))
            db.execute("INSERT INTO minute_upgrade SELECT * FROM traffic_minute ORDER BY 1,2")
            original = db.execute("SELECT * FROM traffic_minute ORDER BY 1,2")
            compact = db.execute("SELECT * FROM minute_upgrade ORDER BY 1,2")
            if original.description != compact.description:
                raise RuntimeError("unexpected minute schema")
            while True:
                batch = original.fetchmany(2048)
                if batch != compact.fetchmany(2048):
                    raise RuntimeError("minute data mismatch")
                if not batch:
                    break
            db.execute("DROP TABLE traffic_minute")
            db.execute("ALTER TABLE minute_upgrade RENAME TO traffic_minute")
            validate(db)
        db.execute("VACUUM")
        validate(db)
    return True


def main() -> None:
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, default=Path.home()/".local/state/clashctl")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("snapshot")
    commands.add_parser("migrate")
    rt = commands.add_parser("restore")
    rt.add_argument("archive", type=Path)
    rt.add_argument("output", type=Path)
    args = parser.parse_args()
    path = args.state_dir / "traffic.sqlite3"
    if args.action == "snapshot":
        print(snapshot(path).name)
    elif args.action == "migrate":
        print("migrated" if migrate(path) else "current")
    else:
        restore(args.archive, args.output)
        print("restored and verified")


if __name__ == "__main__":
    main()
