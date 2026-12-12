from contextlib import closing
import gzip
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "traffic"))
from maintenance import migrate, reader, restore, snapshot
from model import ConnectionSample, Identity
from store import SCHEMA_SQL, TrafficStore


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "traffic.sqlite3"
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript(SCHEMA_SQL.replace(" WITHOUT ROWID", "") +
                             "CREATE INDEX idx_traffic_minute_bucket ON traffic_minute(bucket_start);")
            db.executemany("INSERT INTO traffic_minute VALUES(?,?,?,?,?,?,?,?)", (
                (i * 60, "uid:55", "test", "linux-user", "high", 2*i, 3*i, i)
                for i in range(2051)
            ))
            db.commit()

    @staticmethod
    def rows(path):
        with closing(reader(path)) as db:
            return db.execute("SELECT * FROM traffic_minute ORDER BY 1,2").fetchall()

    def test_upgrade_preserves_rows_and_is_idempotent(self):
        before = self.rows(self.path)
        previous = self.path.stat().st_size
        self.assertTrue(migrate(self.path))
        self.assertEqual(before, self.rows(self.path))
        self.assertFalse(migrate(self.path))
        self.assertLess(self.path.stat().st_size, previous)
        archive, = (self.root / "snapshots").glob("before-upgrade-*.gz")
        dest = self.root / "history.db"
        restore(archive, dest)
        self.assertEqual(before, self.rows(dest))

    def test_refuse_unrecognized_extensions(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE INDEX custom ON traffic_minute(identity_key)")
        before = self.rows(self.path)
        with self.assertRaises(RuntimeError):
            migrate(self.path)
        self.assertEqual(before, self.rows(self.path))

    def test_committed_wal_and_rollover(self):
        store = TrafficStore(self.path)
        self.addCleanup(store.close)
        ident = Identity("account:test", "test", "account", "high")
        store.record_sample([ConnectionSample("x", ident, 10, 20)], 500000)
        store.record_sample([ConnectionSample("x", ident, 123, 445)], 500001)
        folder = self.root / "snapshots"
        folder.mkdir()
        for i in range(1, 19):
            (folder / f"daily-200101{i:02d}.sqlite3.gz").touch()
        (folder / "manual.db").touch()
        archive = snapshot(self.path)
        self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
        self.assertEqual(len(list(folder.glob("daily-*.gz"))), 14)
        self.assertTrue((folder / "manual.db").exists())
        dest = self.root / "restored.db"
        restore(archive, dest)
        self.assertEqual(self.rows(self.path), self.rows(dest))
        self.assertEqual(self.rows(dest)[-1][5:7], (113, 425))
        with self.assertRaises(FileExistsError):
            restore(archive, self.path)
        self.assertEqual(self.rows(self.path), self.rows(dest))

    def test_bad_archive_never_creates_destination(self):
        bad = self.root / "bad.gz"
        bad.write_bytes(b"incomplete")
        dest = self.root / "new.db"
        with self.assertRaises(gzip.BadGzipFile):
            restore(bad, dest)
        self.assertFalse(dest.exists())

    def test_unchanged_socket_renews_before_expiry(self):
        with closing(TrafficStore(self.path)) as store:
            sample = ConnectionSample("same", Identity("k", "test", "account", "high"), 1, 1)
            for t in (10, 11, 12, 70, 250):
                store.record_sample([sample], t)
                last = store.connection.execute("SELECT last_seen FROM connection_state").fetchone()[0]
                self.assertEqual(last, 10 if t < 70 else t)
            store.record_sample([], 500)
            self.assertEqual(store.connection.execute("SELECT count(*) FROM connection_state").fetchone()[0], 0)

    def test_draining_connection_keeps_only_its_own_verified_identity(self):
        owner = Identity("uid:55", "test", "linux-user", "high")
        fallback = Identity("source-ip:127.0.0.1", "127.0.0.1", "source-ip", "low")
        with closing(TrafficStore(self.path)) as store:
            store.record_sample([ConnectionSample("a", owner, 100, 1)], 500000)
            store.record_sample([ConnectionSample("a", fallback, 220, 3),
                                 ConnectionSample("b", fallback, 17, 0)], 500001)
            summary = store.summary(499980)
            self.assertEqual(summary["attributed"], 122)
            self.assertEqual(summary["unattributed"], 17)
            self.assertEqual(summary["users"][0]["user_id"], 55)
            self.assertEqual(summary["users"][0]["confidence"], "medium")
            store.record_sample([ConnectionSample("a", fallback, 1, 1)], 500002)
            self.assertIsNone(store.live()[0]["user_id"])

    def test_stale_or_synthetic_ids_do_not_retain_owner(self):
        owner = Identity("uid:55", "test", "linux-user", "high")
        fallback = Identity("unknown", "Unattributed", "unknown", "low")
        with closing(TrafficStore(self.path)) as store:
            store.record_sample([ConnectionSample("a", owner, 5, 5),
                                 ConnectionSample("synthetic:b", owner, 1, 1)], 500000)
            store.record_sample([ConnectionSample("synthetic:b", fallback, 2, 3)], 500001)
            self.assertIsNone(store.live()[0]["user_id"])
            store.record_sample([ConnectionSample("a", fallback, 6, 6)], 500200)
            self.assertIsNone(store.live()[0]["user_id"])
