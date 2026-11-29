# HANDOFF

- **Finished**:
  - Phase 0, 1 (392 raw), 2 (122 verified, 270 rejected), Phase 3 Pilot of 5, Phase 4 Tier A (10), Tier B (2), and first 78 Tier C (`telios`..`useazza`).
  - Batch 18 finalized: `choppaddi` (score 2 NQ), `yolat` (score 2 NQ), `blink-labs` (score 4 Q), `jumpa` (score 4 Q), `useazza` (score 6 Q).
  - Queue status: `95` `DONE` (`86` in `startups_master.json`: `71` qualified, `15` not qualified; 9 earlier non-master `DONE` rows), `1` `BLOCKED` (`friendnpal`), `26` `PENDING` (`24` Tier C + `2` Tier D).
- **Next**:
  - Audit Batch 19 (`paycashless`, `codar-tech-africa`, `mathesis-analytics`, `regxta`, `timon`) and remaining 21 startups in batches of 5.
  - For `NOT_FOUND` websites (`paycashless`, etc.), verify `*_site_search.json` candidates before finalizing so press/directory links are rejected.
  - Inspect every IG screenshot via `view_file`, finalize via `phase3_finalize_row.ts`, and update `HANDOFF.md` + commit/push every 5 startups.
- **Must Not Redo**:
  - Do NOT re-run Phase 0–2, Pilot 5, `friendnpal`, Tier A (10), Tier B (2), or first 78 Tier C startups (`telios`..`useazza`).
- **Open Problems**:
  - `friendnpal`: HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`BLOCKED`).
  - `peoplepulse`: `/careers` HTTP 500 (`BLOCKED`).
  - `talktu`, `useazza`: footer IG links return HTTP 404 (`THIRD_PARTY_DATA_NOT_FOUND`).
  - `blink-labs`: resolved official `useblinkapp.com` after search auto-selected `partners.circle.com`.
