import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path


def norm_space(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def norm_title(value):
    value = re.sub(r"<[^>]+>", " ", str(value or "").lower())
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return norm_space(value)


def norm_doi(value):
    value = str(value or "").strip().lower()
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value)
    value = re.sub(r"^doi:\s*", "", value)
    return value.strip(" .,;)")


def values_by_item(cur):
    rows = defaultdict(dict)
    query = """
        SELECT itemData.itemID, fields.fieldName, itemDataValues.value
        FROM itemData
        JOIN fields ON fields.fieldID = itemData.fieldID
        JOIN itemDataValues ON itemDataValues.valueID = itemData.valueID
        WHERE fields.fieldName IN ('title','DOI','date','publicationTitle','abstractNote')
    """
    for item_id, field, value in cur.execute(query):
        rows[item_id][field] = value
    return rows


def main():
    parser = argparse.ArgumentParser(description="Read-only audit for a BOF steel-slag Zotero library.")
    parser.add_argument("--db", default=r"D:\zotero\Zotero\zotero.sqlite")
    parser.add_argument("--out", default="screening_outputs")
    args = parser.parse_args()

    db = Path(args.db)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=30)
    cur = con.cursor()
    deleted = {row[0] for row in cur.execute("SELECT itemID FROM deletedItems").fetchall()}
    type_names = dict(cur.execute("SELECT itemTypeID, typeName FROM itemTypes").fetchall())
    values = values_by_item(cur)

    regular = []
    top_attachments = []
    by_doi = defaultdict(list)
    by_title = defaultdict(list)

    attachment_rows = {
        row[0]: row
        for row in cur.execute(
            "SELECT itemID, parentItemID, contentType, path FROM itemAttachments"
        ).fetchall()
    }

    for item_id, item_type_id, key in cur.execute(
        "SELECT itemID, itemTypeID, key FROM items WHERE libraryID=1"
    ).fetchall():
        if item_id in deleted:
            continue
        item_type = type_names.get(item_type_id, "")
        meta = values.get(item_id, {})
        if item_type == "attachment":
            att = attachment_rows.get(item_id)
            if att and att[1] is None:
                top_attachments.append(
                    {
                        "key": key,
                        "title": meta.get("title", ""),
                        "contentType": att[2],
                        "path": att[3],
                    }
                )
            continue
        if item_type in {"note", "annotation"}:
            continue
        row = {
            "itemID": item_id,
            "key": key,
            "itemType": item_type,
            "title": meta.get("title", ""),
            "doi": norm_doi(meta.get("DOI", "")),
            "norm_title": norm_title(meta.get("title", "")),
            "date": meta.get("date", ""),
            "publicationTitle": meta.get("publicationTitle", ""),
        }
        regular.append(row)
        if row["doi"]:
            by_doi[row["doi"]].append(row)
        if row["norm_title"]:
            by_title[row["norm_title"]].append(row)

    duplicate_groups = []
    seen = set()
    for basis, groups in [("doi", by_doi), ("title", by_title)]:
        for value, group in groups.items():
            if len(group) < 2:
                continue
            keys = tuple(sorted(row["key"] for row in group))
            if keys in seen:
                continue
            seen.add(keys)
            duplicate_groups.append(
                {
                    "basis": basis,
                    "value": value,
                    "keys": [row["key"] for row in group],
                    "titles": [row["title"] for row in group],
                }
            )

    payload = {
        "db": str(db),
        "regular_item_count": len(regular),
        "type_counts": dict(Counter(row["itemType"] for row in regular)),
        "top_level_attachment_count": len(top_attachments),
        "duplicate_group_count": len(duplicate_groups),
        "duplicate_groups": duplicate_groups,
        "top_level_attachments": top_attachments,
    }
    target = out_dir / "zotero_bof_readonly_audit.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in [
        "regular_item_count",
        "type_counts",
        "top_level_attachment_count",
        "duplicate_group_count",
    ]}, ensure_ascii=False, indent=2))
    print(target)
    con.close()


if __name__ == "__main__":
    main()
