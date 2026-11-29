# HANDOFF

- **Finished**:
  - Phase 0, 1 (392 raw), 2 (122 verified, 270 rejected), Phase 3 Pilot of 5, Phase 4 Batches 2–21 (`110 DONE`, `1 BLOCKED`).
  - Manual IG corrections completed & verified: `vendy` (`@usevendyhq`, score `6` Q) and `useazza` (`@useazza.hq`, score `4` Q).
  - Batch 21 finalized: `varsity-scape` (4 Q), `smartel-agritech` (4 Q), `acceede` (7 Q), `all-arbitrates` (6 Q), `socialsign` (6 Q).
  - Queue status: `110 DONE` (`101` in `startups_master.json`), `1 BLOCKED` (`friendnpal`), `11 PENDING` (`11` Tier C).
- **Next**:
  - Audit Batch 22 (`neural-forge`, `nexa-ai`, `mamaalert`, `uri-social`, `vhorde`) and remaining 6 startups in Batches 23–24 (`5 + 1`).
  - Reconcile 10 legacy-schema `DONE` rows (`adaptive-atelier` + 9 missing from `startups_master.json`), then run Phase 5 and Phase 6.
- **Must Not Redo**:
  - Do NOT re-run Phase 0–2, Pilot 5, `friendnpal`, or any completed Batch 2–21 startups.
- **Open Problems**:
  - `friendnpal`: HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`BLOCKED`).
  - `all-arbitrates`: website IG `@all_arbitrate` returns HTTP 404 (`NO_IG_FOUND`).
  - `socialsign`: no standalone domain found (`NOT_FOUND`, SMEDAN pitch page only).
