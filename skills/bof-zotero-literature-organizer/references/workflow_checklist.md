# Workflow Checklist

## Local Zotero Health

1. Check Zotero is running.
2. Check `http://127.0.0.1:23119`.
3. Check local API and connector API version.
4. If API calls fail, distinguish:
   - Zotero not running
   - local API disabled
   - proxy interfering with localhost
   - API route not implemented

Known good local data path for this machine:

`D:\zotero\Zotero\zotero.sqlite`

Known Zotero executable:

`D:\zotero\zotero.exe`

## Duplicate Cleanup

1. Group regular parent items by normalized DOI and normalized title.
2. Only auto-confirm duplicate when DOI and title agree.
3. Pick the keep item by PDF presence, DOI, publication metadata, tags, and latest version.
4. Merge unique collection memberships to the kept item.
5. Merge unique tags.
6. Reparent distinct notes.
7. Move duplicate parents and their duplicate children to Zotero trash.
8. Reopen Zotero and verify duplicate groups are gone.

## Top-Level PDF Cleanup

1. Count top-level items by type.
2. List top-level attachments.
3. Match top-level PDFs to parent records by normalized title and fuzzy search.
4. If parent has a PDF and top-level PDF has no annotations, move top-level PDF to trash.
5. If no parent exists and the PDF file exists, keep it and flag for metadata creation.
6. If attachment record has no local PDF file, treat as stale and move to trash after annotation check.

## Classification Write

1. Generate a plan file.
2. Review `move_to_07` versus `cross_07_keep_main`.
3. Create missing collection leaves before item moves.
4. For move-to-07 cases, remove main-branch collection memberships and add root, `07` parent, and target leaf.
5. For cross cases, add only the `07` leaf when direct parent-count duplication should be avoided.
6. Update item modification fields and mark `synced=0`.
7. Reopen Zotero and verify:
   - all planned rows applied
   - no missing target leaves
   - no item directly hangs under multiple top-level parents unless intentionally required
   - duplicate and top-level attachment counts are stable
