---
name: bof-zotero-literature-organizer
description: Use for BOF/converter steel slag Zotero literature-library organization: checking local Zotero health, auditing duplicate items and orphan/top-level PDFs, verifying PDF-to-record identity, planning and applying Zotero collection classification, and keeping BOF steel slag as the main taxonomy while routing explicit non-BOF wastes to an "other solid wastes" branch. Trigger when the user mentions 转炉钢渣, BOF slag, converter slag, Zotero classification, PDF attachment cleanup, duplicate Zotero records, or steel-slag carbonation literature database maintenance.
---

# BOF Zotero Literature Organizer

## Purpose

Use this skill to organize a Zotero library for BOF/converter steel-slag carbonation literature. The durable goal is a clean Zotero library, not bulk PDF downloading.

Default posture:

- Separate local Zotero maintenance from new web literature search.
- Prefer live local checks over assumptions.
- Generate a plan table before any Zotero write.
- Back up `zotero.sqlite` before direct SQLite writes.
- Write to Zotero only after the user has requested execution or the current task already clearly authorizes it.

## Quick Workflow

1. Check Zotero status with the Zotero skill or local API.
2. If local API is unstable, inspect `D:\zotero\Zotero\zotero.sqlite` only after closing Zotero or opening SQLite read-only.
3. Run a read-only audit before changing anything:

```powershell
py D:\Codex\skills\bof-zotero-literature-organizer\scripts\zotero_bof_audit.py --db D:\zotero\Zotero\zotero.sqlite --out <workspace>\screening_outputs
```

4. For classification tasks, read `references\classification_rules.md`.
5. For cleanup or write tasks, read `references\workflow_checklist.md`.
6. Make a plan file first, preferably `.xlsx` plus `.json`.
7. Before writing, create a timestamped database backup beside `zotero.sqlite`.
8. After writing, reopen Zotero and verify counts, target collections, duplicates, and orphan attachments.

## Classification Rules

Load `references\classification_rules.md` when classifying or reclassifying papers.

Core rule: categories outside `07_其他固废矿化与负碳材料` should represent BOF/converter steel slag. If a paper only says `steel slag` and does not explicitly say EAF, LF, AOD, stainless steel slag, blast furnace slag, carbide slag, recycled concrete, fly ash, red mud, tailings, or another non-BOF material, treat it as BOF/converter steel slag for this project.

Explicit non-BOF materials go under `07_其他固废矿化与负碳材料` and then into a specific `07.xx` leaf.

## Cleanup Rules

When auditing Zotero:

- Count Zotero UI-style top-level items separately from regular literature records. Top-level PDFs can inflate counts.
- Treat duplicate records as safe to delete only after DOI and normalized title match.
- Before deleting duplicates, merge unique collection memberships, tags, and distinct notes into the kept parent item.
- Check orphan/top-level PDF attachments. If an exact parent record already has a PDF, the top-level PDF is probably duplicate; if no parent exists, keep it and flag it as needing metadata.
- Do not delete unreadably mismatched PDFs; move them to a review list.

## PDF Downloading

This skill does not assume automatic PDF downloading is useful. In the original project, automated PDF discovery/download was low value; manual download plus Zotero verification was the effective path.

Keep automated download scripts out of the core workflow unless the user explicitly asks to search for lawful/open PDFs.

## Outputs

Use clear, stable names:

- `zotero_duplicate_audit.xlsx`
- `zotero_top_level_pdf_audit.xlsx`
- `zotero_classification_plan.xlsx`
- `zotero_classification_applied.json`
- `zotero_classification_verify.json`

For formal deliverables, overwrite the existing target file unless the user asks for versions.

## Safety

Never perform destructive Zotero changes without one of these:

- a confirmed plan and backup,
- an explicit user instruction to execute a previously prepared plan,
- or a clearly authorized continuation of the current cleanup task.

Prefer moving questionable files or records into review/trash over permanent deletion.
