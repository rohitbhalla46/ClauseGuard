"""SQLite store: contracts, versioning threads, red lines, and user profiles."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "clauseguard.db"


def conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.executescript("""
        CREATE TABLE IF NOT EXISTS contracts(
            id INTEGER PRIMARY KEY,
            name TEXT,
            created TEXT,
            start_date TEXT,
            base TEXT,
            thread_id INTEGER,
            version_num INTEGER DEFAULT 1,
            version_notes TEXT DEFAULT '',
            profile TEXT DEFAULT 'balanced'
        );
        CREATE TABLE IF NOT EXISTS redlines(id INTEGER PRIMARY KEY, kind TEXT, value TEXT);
    """)

    # Safe migration for existing DB files
    cols = {row[1] for row in c.execute("PRAGMA table_info(contracts)").fetchall()}
    if "thread_id" not in cols:
        c.execute("ALTER TABLE contracts ADD COLUMN thread_id INTEGER")
    if "version_num" not in cols:
        c.execute("ALTER TABLE contracts ADD COLUMN version_num INTEGER DEFAULT 1")
    if "version_notes" not in cols:
        c.execute("ALTER TABLE contracts ADD COLUMN version_notes TEXT DEFAULT ''")
    if "profile" not in cols:
        c.execute("ALTER TABLE contracts ADD COLUMN profile TEXT DEFAULT 'balanced'")

    # Ensure existing records have a valid thread_id
    c.execute("UPDATE contracts SET thread_id = id WHERE thread_id IS NULL")
    c.commit()
    return c


def _row(r):
    return {
        "id": r["id"],
        "name": r["name"],
        "created": r["created"],
        "start_date": r["start_date"],
        "thread_id": r["thread_id"] or r["id"],
        "version_num": r["version_num"] or 1,
        "version_notes": r["version_notes"] or "",
        "profile": r["profile"] or "balanced",
        "base": json.loads(r["base"])
    }


def add_contract(name, base, thread_id=None, version_num=1, version_notes="", profile="balanced"):
    with conn() as c:
        cur = c.execute(
            "INSERT INTO contracts(name, created, base, thread_id, version_num, version_notes, profile) VALUES(?,?,?,?,?,?,?)",
            (name, datetime.now().isoformat(timespec="seconds"), json.dumps(base), thread_id, version_num, version_notes, profile)
        )
        cid = cur.lastrowid
        if thread_id is None:
            c.execute("UPDATE contracts SET thread_id = ? WHERE id = ?", (cid, cid))
        return cid


def add_version(parent_cid: int, name: str, base: dict, version_notes: str = ""):
    """Creates a new version of an existing contract thread."""
    parent = get_contract(parent_cid)
    if not parent:
        raise ValueError("Parent contract not found")
    thread_id = parent["thread_id"] or parent["id"]
    with conn() as c:
        row = c.execute("SELECT MAX(version_num) as max_v FROM contracts WHERE thread_id = ?", (thread_id,)).fetchone()
        next_v = (row["max_v"] or 1) + 1
        return add_contract(
            name=name or f"{parent['name']} (v{next_v})",
            base=base,
            thread_id=thread_id,
            version_num=next_v,
            version_notes=version_notes,
            profile=parent.get("profile", "balanced")
        )


def get_contract(cid):
    with conn() as c:
        r = c.execute("SELECT * FROM contracts WHERE id=?", (cid,)).fetchone()
    return _row(r) if r else None


def list_contracts():
    with conn() as c:
        return [_row(r) for r in c.execute("SELECT * FROM contracts ORDER BY id DESC")]


def get_timeline(cid):
    """Returns all versions in this contract's thread, ordered by version number."""
    item = get_contract(cid)
    if not item:
        return []
    thread_id = item["thread_id"]
    with conn() as c:
        rows = c.execute("SELECT * FROM contracts WHERE thread_id = ? ORDER BY version_num ASC, id ASC", (thread_id,)).fetchall()
        return [_row(r) for r in rows]


def set_profile(cid: int, profile_key: str):
    with conn() as c:
        c.execute("UPDATE contracts SET profile = ? WHERE id = ?", (profile_key, cid))


def delete_contract(cid):
    with conn() as c:
        c.execute("DELETE FROM contracts WHERE id=?", (cid,))


def set_start_date(cid, d):
    with conn() as c:
        c.execute("UPDATE contracts SET start_date=? WHERE id=?", (d, cid))


def list_redlines():
    with conn() as c:
        return [{"id": r["id"], "kind": r["kind"], "value": r["value"]} for r in c.execute("SELECT * FROM redlines ORDER BY id")]


def add_redline(kind, value):
    with conn() as c:
        return c.execute("INSERT INTO redlines(kind, value) VALUES(?,?)", (kind, str(value))).lastrowid


def delete_redline(rid):
    with conn() as c:
        c.execute("DELETE FROM redlines WHERE id=?", (rid,))
