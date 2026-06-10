# Zotero Literature Organization Checklist

## Local Zotero Health

1. Confirm Zotero is running when using the local API.
2. Check `http://127.0.0.1:23119` if connector/local API access is needed.
3. If API calls fail, distinguish:
   - Zotero not running;
   - local API disabled or unavailable;
   - proxy interfering with localhost;
   - requested API route not implemented;
   - user library path mismatch.
4. If inspecting SQLite directly, open `zotero.sqlite` read-only whenever possible.

## Read-Only Audit

1. Count regular parent literature items separately from attachment items.
2. Count item types.
3. Group likely duplicates by normalized DOI.
4. Group possible duplicates by normalized title.
5. List top-level attachments.
6. List attachment records with missing local files when possible.
7. Export machine-readable JSON and, when useful, a spreadsheet for manual review.

## Duplicate Cleanup

1. Confirm duplicate evidence from DOI, title, year, authors, and publication.
2. Select the best keep item.
3. Merge unique collection memberships.
4. Merge unique tags.
5. Preserve distinct notes.
6. Compare child attachments.
7. Move duplicate parent items to Zotero trash only after review.
8. Verify duplicate groups after cleanup.

## Top-Level PDF Cleanup

1. Match top-level PDFs to parent records by title, DOI, file name, and PDF text where available.
2. If the parent already has the same PDF and no unique annotations are present, mark the top-level PDF as removable.
3. If no parent exists, keep the PDF and flag it for metadata creation.
4. If the file is missing, treat the attachment record as stale and review before trashing.

## Classification Write

1. Generate a plan file before writing.
2. Review primary classification versus cross-classification.
3. Create missing collection leaves before moving items.
4. Apply changes in batches when the plan is large.
5. Avoid unintended duplication under broad parent collections.
6. Reopen Zotero and verify:
   - all planned rows applied;
   - no missing target collections;
   - duplicate counts are stable or improved;
   - top-level attachment counts are explained;
   - manual-review cases remain visible.

