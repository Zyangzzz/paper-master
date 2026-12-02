#!/usr/bin/env python3
"""Read-only audit of existing Obsidian literature note locations against Zotero.

Prints only changed or ambiguous notes as JSON. Never modifies either database or vault.
Copies the live SQLite database and WAL to a temporary snapshot before querying.
"""

import argparse
import json
import re
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path


def field(text: str, name: str) -> str:
    match = re.search(rf"(?m)^{re.escape(name)}:\s*(.*)$", text)
    if not match:
        return ""
    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        return value[1:-1]
    return value


def safe_name(name: str) -> str:
    replacements = str.maketrans({"/": "／", "\\": "＼", ":": "：", "*": "＊", "?": "？", '"': "＂", "<": "＜", ">": "＞", "|": "｜"})
    value = "".join("＿" if ord(char) < 32 else char for char in name.translate(replacements))
    value = value.strip().rstrip(". ")
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    if not value or value.split(".", 1)[0].upper() in reserved:
        value = "＿" + value
    return value


def audit(vault: Path, db_path: Path) -> dict:
    root = vault / "Zotero"
    if not root.is_dir() or not db_path.is_file():
        raise ValueError("Vault/Zotero or Zotero database not found")
    wal = Path(str(db_path) + "-wal")
    for attempt in range(3):
        before = [(p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None for p in (db_path, wal)]
        with tempfile.TemporaryDirectory(prefix="zotero-audit-") as tmp:
            snapshot = Path(tmp) / "zotero.sqlite"
            shutil.copy2(db_path, snapshot)
            if wal.exists() and wal.stat().st_size:
                shutil.copy2(wal, Path(str(snapshot) + "-wal"))
            after = [(p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None for p in (db_path, wal)]
            if before != after:
                continue
            with sqlite3.connect(snapshot) as db:
                if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                    continue
                collections = {
                    row[0]: (row[1], row[2])
                    for row in db.execute("SELECT collectionID, collectionName, parentCollectionID FROM collections")
                }
                membership = {}
                for key, cid in db.execute(
                    "SELECT i.key, ci.collectionID FROM collectionItems ci "
                    "JOIN items i ON i.itemID = ci.itemID"
                ):
                    membership.setdefault(key, set()).add(cid)
                key_counts = {}
                for (key,) in db.execute("SELECT key FROM items"):
                    key_counts[key] = key_counts.get(key, 0) + 1
            break
    else:
        raise ValueError("Could not obtain a stable Zotero snapshot after 3 attempts")

    def collection_path(cid: int) -> str:
        parts, seen = [], set()
        while cid:
            if cid in seen or cid not in collections:
                raise ValueError(f"Invalid collection ancestry at {cid}")
            seen.add(cid)
            name, parent = collections[cid]
            parts.append(safe_name(name))
            cid = parent
        return "/".join(reversed(parts))

    changes = []
    checked = 0
    for note in root.rglob("*.md"):
        if "模板" in note.parts or note.name == "_分类综述.md":
            continue
        content = note.read_text(encoding="utf-8")
        key = field(content, "zotero_key")
        if not key or "〈" in key:
            continue
        checked += 1
        if key not in key_counts:
            changes.append({"type": "missing_zotero", "key": key, "note": str(note)})
            continue
        if key_counts[key] > 1:
            changes.append({"type": "ambiguous_key", "key": key, "note": str(note)})
            continue
        members = membership.get(key, set())
        prior_id = field(content, "zotero_collection_id")
        prior_path = field(content, "zotero_collection")
        prior_all = {int(x) for x in re.findall(r"\d+", field(content, "zotero_collection_ids"))}
        selected = int(prior_id) if prior_id.isdigit() and int(prior_id) in members else None
        if selected is None:
            matches = [cid for cid in members if collection_path(cid) == prior_path]
            if len(matches) == 1:
                selected = matches[0]
            elif len(members) == 1:
                selected = next(iter(members))
        if selected is None:
            changes.append({
                "type": "needs_primary_selection", "key": key, "note": str(note),
                "candidates": [{"id": cid, "path": collection_path(cid)} for cid in sorted(members)],
            })
            continue
        target_path = collection_path(selected)
        expected = root / target_path / note.name
        reasons = []
        if note != expected:
            reasons.append("move")
        if prior_id != str(selected) or prior_path != target_path:
            reasons.append("update_primary_metadata")
        if prior_all and prior_all != members:
            reasons.append("update_secondary_links")
        if reasons:
            changes.append({
                "type": "change", "key": key, "note": str(note),
                "target": str(expected), "primary_id": selected,
                "primary_path": target_path, "all_collection_ids": sorted(members),
                "reasons": reasons, "target_exists": expected.exists() and expected != note,
            })
    return {"checked_notes": checked, "changes": changes}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", required=True, type=Path)
    parser.add_argument("--db", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.vault.expanduser(), args.db.expanduser()), ensure_ascii=False, indent=2))
        return 0
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"sync_audit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
