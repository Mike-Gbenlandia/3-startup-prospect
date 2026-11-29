# HANDOFF

- **Finished**:
  - Phase 0, 1 (392 raw), 2 (122 verified, 270 rejected), Phase 3 Pilot of 5, Phase 4 Tier A (10), Tier B (2), and first 88 Tier C/D (`telios`..`rigo`).
  - Batch 20 finalized: `data-entry-academy` (score 6 Q), `african-intelligence-cloud` (score 6 Q), `flezpay` (score 5 Q), `tradevu` (score 3 NQ), `rigo` (score 4 Q).
  - Queue status: `105` `DONE` (`96` in `startups_master.json`: `80` qualified, `16` not qualified; 9 earlier non-master `DONE` rows), `1` `BLOCKED` (`friendnpal`), `16` `PENDING` (`16` Tier C).
- **Next**:
  - Audit Batch 21 (`varsity-scape`, `smartel-agritech`, `acceede`, `all-arbitrates`, `socialsign`) and remaining 11 startups in batches 22–24 (`5 + 5 + 1`).
  - Reconcile 10 legacy-schema `DONE` rows (`adaptive-atelier` + 9 missing from `startups_master.json`), then execute Phase 5 and Phase 6.
- **Must Not Redo**:
  - Do NOT re-run Phase 0–2, Pilot 5, `friendnpal`, Tier A (10), Tier B (2), or first 88 Tier C/D startups (`telios`..`rigo`).
- **Open Problems**:
  - `friendnpal`: HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`BLOCKED`).
  - `peoplepulse`: `/careers` HTTP 500 (`BLOCKED`).
  - `talktu`, `useazza`, `codar-tech-africa`: website Instagram URLs return HTTP 404 (`NO_IG_FOUND`).
  - `rigo`: `rigohq.com/about-us` HTTP 404 (supplemented with `rigofinance.com/about-us/`).
