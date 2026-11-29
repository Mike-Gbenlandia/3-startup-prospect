# HANDOFF

- **Finished**:
  - Phase 0–4 completed (`392` raw, `122` verified, `270` rejected, `121 DONE`, `1 BLOCKED` `friendnpal`).
  - Full 121-row Phase 4 output backed up to `evidence/phase4/startups_audited_all.{json,csv}`.
  - Phase 5 completed via `tools/phase5_select.py`: `82` unique qualified rows finalized in `startups_master.{json,csv}` (`A: 8, B: 3, C: 68, D: 3`, max 8/industry, Rule 12 non-padding applied, `18` excluded in `evidence/phase5/phase5_selection_summary.json`).
- **Next**:
  - Phase 6: re-verify 15 random final rows (`sample_15.json`), run script-computed `run_log.jsonl` tool receipt, check final Firecrawl credits, write `FINAL_REPORT.md`, commit & push.
- **Must Not Redo**:
  - Do NOT re-run Phase 0–5 or pad the final 82-row list.
- **Open Problems**:
  - `friendnpal`: HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`BLOCKED`).
  - `prodevs`, `sproutly`, `electrify-microgrid-limited`, `useazza`, and 14 cap-excluded startups remain in `evidence/phase4/startups_audited_all.*` (`phase5_selection_summary.json` details all 18 qualified exclusions).
