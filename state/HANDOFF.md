# HANDOFF

- **Finished**:
  - Phase 0, 1 (392 raw), 2 (122 verified, 270 rejected), Phase 3 Pilot of 5, Phase 4 Tier A (10), Tier B (2), and first 73 Tier C (`telios`..`talktu`).
  - Batch 17 finalized: `skillup-africa` (score 5 Q), `ribara-analytica` (score 6 Q), `skilladder` (score 6 Q), `efiwe` (score 5 Q), `talktu` (score 6 Q).
  - Queue status: `90` `DONE` (`81` in `startups_master.json`: `68` qualified, `13` not qualified; 9 earlier non-master `DONE` rows), `1` `BLOCKED` (`friendnpal`), `31` `PENDING` (`29` Tier C + `2` Tier D).
- **Next**:
  - Audit Batch 18 (`choppaddi`, `yolat`, `blink-labs`, `jumpa`, `useazza`) and remaining 26 startups in batches of 5.
  - For `NOT_FOUND` websites (`blink-labs`, `jumpa`, etc.), verify `*_site_search.json` candidates before finalizing so press/directory links are rejected.
  - Inspect every IG screenshot via `view_file`, finalize via `phase3_finalize_row.ts`, and update `HANDOFF.md` + commit/push every 5 startups.
- **Must Not Redo**:
  - Do NOT re-run Phase 0–2, Pilot 5, `friendnpal`, Tier A (10), Tier B (2), or first 73 Tier C startups (`telios`..`talktu`).
- **Open Problems**:
  - `friendnpal`: HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`BLOCKED`).
  - `peoplepulse`: `/careers` HTTP 500 (`BLOCKED`).
  - `talktu`: footer IG `@talktu.speech` returns HTTP 404 (`THIRD_PARTY_DATA_NOT_FOUND`).
  - `ribara-analytica`: `ribara.co` resolved manually after search returned `flipbz.org` article.
