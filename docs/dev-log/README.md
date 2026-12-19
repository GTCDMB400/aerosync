# AeroSync development log (preserved copy)

These files were copied from the private repository [GTCDMB400/AeroSync-Dev-Log](https://github.com/GTCDMB400/AeroSync-Dev-Log) so the AeroSync development history remains available if that separate repo is later deleted. The original text is kept in full. This copy does not replace the shorter notes already in `docs/` or the current `DATABASE.md`.

AeroSync-Dev-Log itself was not modified.

## Source

- Dev-log `main` at commit `ee0a4d78717a2eccf3c0d2ccb165e514ad8dca55`
- Dev-log `Docs` branch at commit `3681a2cc1f93b48a2e65293411202c65453df912`, only where that branch still has text that `main` no longer contains

## Layout

| Path | Origin |
| --- | --- |
| `README.from-AeroSync-Dev-Log.md` | Dev-log `main` `README.md` (renamed so this index can use `README.md`) |
| `ARCHITECTURE.md`, `DATABASE.md`, `DECISIONS.md`, `EXPERIMENTS.md`, `LICENSE`, `ROADMAP.md`, `SECURITY.md`, `VISION.md` | Dev-log `main` |
| `docs/` | Day 1–5 engineering logs from dev-log `main` |
| `code/profile_manager.md` | Dev-log `main` |
| `from-Docs-branch/` | Earlier drafts from the `Docs` branch |
| `archive/AeroSync-3-vps-snapshot/` | Older VPS backend/frontend files that differ from the current app |

The shorter `docs/DAY-4-ENGINEERING-LOG.md` and `docs/DAY-5-ENGINEERING-LOG.md` already in this repository were left unchanged. The fuller originals live under `docs/dev-log/docs/`.

## Skipped

- `Docs` branch files that are identical to current dev-log `main`: `DAY-1-FOUNDATION.md`, `DAY-1-MVP-LOG`, `docs/DAY-2-MVP-LOG.md`, and `VISION.md`. The `Docs` branch `ROADMAP.md` is the same text as current `VISION.md`.
- VPS snapshot files that are already byte-identical in this repository, including `backend/database.py` and many unchanged frontend assets and components.
- No `.env` files with real credentials, databases, or token files were present in the snapshot. The copied `.env.example` files contain empty placeholders only.
