# Zotero Literature Organizer Skill

This repository publishes a general-purpose Codex skill for organizing Zotero literature libraries.

## Skill

- `skills/zotero-literature-organizer`

## What It Helps With

- Zotero local health checks
- read-only library audits
- duplicate reference detection
- top-level/orphan PDF attachment review
- collection classification planning
- safe cleanup workflow design
- post-change verification

## Safety Notes

- The audit script opens `zotero.sqlite` in read-only mode.
- The skill instructs Codex to make a plan and backup before any write operation.
- Do not commit local Zotero databases, PDFs, credentials, backups, or Codex runtime state.
