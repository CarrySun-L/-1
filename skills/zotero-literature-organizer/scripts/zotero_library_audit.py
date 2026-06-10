import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path


def normalize_doi(value):
    if not value:
        return ""
    value = value.strip().lower()
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value)
    value = re.sub(r"^doi:\s*", "", value)
    return value.strip()


def normalize_title(value):
    if not value:
        return ""
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def fetch_field_map(cur, field_name):
    row = cur.execute("SELECT fieldID FROM fields WHERE fieldName = ?", (field_name,)).fetchone()
    if not row:
        return {}
    field_id = row[0]
    query = """
        SELECT itemData.itemID, itemDataValues.value
        FROM itemData
        JOIN itemDataValues ON itemData.valueID = itemDataValues.valueID
        WHERE itemData.fieldID = ?
    """
    return {item_id: value for item_id, value in cur.execute(query, (field_id,)).fetchall()}


def audit(db_path, out_dir):
    db = Path(db_path)
    if not db.exists():
        raise FileNotFoundError(f"Zotero database not found: {db}")

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=30)
    cur = con.cursor()

    deleted = {row[0] for row in cur.execute("SELECT itemID FROM deletedItems").fetchall()}
    item_types = dict(cur.execute("SELECT itemTypeID, typeName FROM itemTypes").fetchall())
    titles = fetch_field_map(cur, "title")
    dois = fetch_field_map(cur, "DOI")

    attachment_rows = {
        item_id: {
            "parentItemID": parent_id,
            "contentType": content_type,
            "path": path,
        }
        for item_id, parent_id, content_type, path in cur.execute(
            "SELECT itemID, parentItemID, contentType, path FROM itemAttachments"
        ).fetchall()
    }

    literature_items = []
    top_level_attachments = []
    type_counts = Counter()
    by_doi = defaultdict(list)
    by_title = defaultdict(list)

    for item_id, item_type_id, library_id, key in cur.execute(
        "SELECT itemID, itemTypeID, libraryID, key FROM items"
    ).fetchall():
        if item_id in deleted:
            continue
        item_type = item_types.get(item_type_id, str(item_type_id))

        if item_type == "attachment":
            att = attachment_rows.get(item_id, {})
            if att.get("parentItemID") is None:
                top_level_attachments.append(
                    {
                        "itemID": item_id,
                        "key": key,
                        "title": titles.get(item_id, ""),
                        "contentType": att.get("contentType"),
                        "path": att.get("path"),
                    }
                )
            continue

        if item_type in {"note", "annotation"}:
            type_counts[item_type] += 1
            continue

        title = titles.get(item_id, "")
        doi = normalize_doi(dois.get(item_id, ""))
        record = {
            "itemID": item_id,
            "key": key,
            "itemType": item_type,
            "title": title,
            "DOI": doi,
        }
        literature_items.append(record)
        type_counts[item_type] += 1

        if doi:
            by_doi[doi].append(record)
        normalized_title = normalize_title(title)
        if normalized_title:
            by_title[normalized_title].append(record)

    duplicate_groups = []
    for doi, rows in sorted(by_doi.items()):
        if len(rows) > 1:
            duplicate_groups.append({"basis": "doi", "value": doi, "items": rows})
    for title, rows in sorted(by_title.items()):
        if len(rows) > 1:
            duplicate_groups.append({"basis": "title", "value": title, "items": rows})

    payload = {
        "db": str(db),
        "literature_item_count": len(literature_items),
        "type_counts": dict(type_counts),
        "top_level_attachment_count": len(top_level_attachments),
        "duplicate_group_count": len(duplicate_groups),
        "duplicate_groups": duplicate_groups,
        "top_level_attachments": top_level_attachments,
    }

    target = out / "zotero_library_readonly_audit.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "literature_item_count": payload["literature_item_count"],
        "type_counts": payload["type_counts"],
        "top_level_attachment_count": payload["top_level_attachment_count"],
        "duplicate_group_count": payload["duplicate_group_count"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(target)

    con.close()


def main():
    parser = argparse.ArgumentParser(description="Read-only Zotero library audit.")
    parser.add_argument("--db", required=True, help="Path to zotero.sqlite")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()
    audit(args.db, args.out)


if __name__ == "__main__":
    main()
