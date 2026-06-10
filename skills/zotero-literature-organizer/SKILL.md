---
name: zotero-literature-organizer
description: Use for general Zotero literature library organization: local Zotero health checks, read-only library audits, duplicate detection, top-level/orphan PDF attachment review, classification planning, safe collection cleanup, and post-change verification. Trigger when the user mentions Zotero library cleanup, reference deduplication, PDF attachment organization, collection classification, bibliography database maintenance, or literature-library QA.
---

# Zotero Literature Organizer

## Purpose

Use this skill to organize a Zotero literature library safely and reproducibly. It is designed for general academic libraries rather than one specific research topic.

Core goals:

- Keep Zotero metadata, PDFs, notes, tags, and collections consistent.
- Detect likely duplicate records without losing useful child data.
- Identify top-level/orphan PDF attachments that may not belong to a parent item.
- Build a classification or reclassification plan before writing changes.
- Verify the library after any cleanup or classification operation.

## Default Posture

- Separate local Zotero maintenance from new web literature search.
- Prefer live local checks over assumptions.
- Start with read-only audits whenever possible.
- Generate a plan table before any Zotero write.
- Back up `zotero.sqlite` before direct SQLite writes.
- Write to Zotero only after the user has clearly requested execution.
- Treat deletion as the final step, not the first step.

## Quick Workflow

1. Check whether Zotero is running and whether the local API is reachable.
2. Locate the active Zotero data directory and `zotero.sqlite`.
3. Run a read-only audit:

```powershell
py <skill_dir>\scripts\zotero_library_audit.py --db <path_to_zotero.sqlite> --out <workspace>\zotero_audit_outputs
```

4. Review duplicate groups and top-level attachments.
5. If classification is requested, create a collection plan before writing.
6. If cleanup/write is approved, back up `zotero.sqlite` first.
7. Apply changes in small batches when risk is non-trivial.
8. Reopen Zotero and verify counts, duplicates, attachments, and target collections.

## Duplicate Cleanup Rules

Only treat records as safe duplicates when strong identity evidence agrees:

- normalized DOI match, or
- normalized title match plus compatible year/authors/publication metadata.

Before moving duplicates to trash:

- choose the keep item using PDF presence, DOI, complete metadata, notes, tags, and collection coverage;
- merge unique collection memberships into the kept item;
- preserve distinct tags;
- preserve or reparent distinct notes;
- check whether child PDF attachments differ;
- keep uncertain cases in a manual-review list.

Do not permanently delete items during the first cleanup pass. Prefer Zotero trash or a review list.

## PDF Attachment Review

Top-level PDF attachments can inflate apparent library counts and hide records without metadata.

Audit separately:

- regular parent literature items;
- top-level attachment items;
- child attachments under parent items;
- attachment records whose local PDF file is missing;
- PDFs that appear to match an existing parent record;
- PDFs with annotations or notes that should not be discarded.

If a top-level PDF exactly matches a parent that already has the same PDF, it may be a removable duplicate after annotation and metadata checks. If no parent record exists, keep it and flag it for metadata creation.

## Classification Planning

For collection classification or reclassification:

- define the target taxonomy before writing;
- keep parent and leaf collection behavior explicit;
- distinguish primary classification from cross-classification;
- avoid duplicating items across broad parent collections unless intentional;
- use title/abstract first, then PDF methods or full text when needed;
- record evidence for uncertain or manually reviewed decisions.

Recommended plan columns:

- Zotero key or item ID
- title
- DOI
- current collections
- proposed collections
- action
- evidence
- confidence
- manual-review reason

## Outputs

Use stable, descriptive filenames:

- `zotero_library_readonly_audit.json`
- `zotero_duplicate_audit.xlsx`
- `zotero_top_level_pdf_audit.xlsx`
- `zotero_classification_plan.xlsx`
- `zotero_cleanup_applied.json`
- `zotero_cleanup_verify.json`

For formal deliverables, overwrite the existing target file unless the user asks for versions.

## Safety

Never perform destructive Zotero changes without one of these:

- a confirmed plan and backup;
- an explicit user instruction to execute a prepared plan;
- or a clearly authorized continuation of the current cleanup task.

For high-risk operations, prefer:

- read-only audit first;
- backup second;
- small batch write third;
- verification last.

