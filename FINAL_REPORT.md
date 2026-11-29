# Final Research & Verification Report

**Project**: Nigerian Early-Stage Startup Marketing Prospecting  
**Window Audited**: Announcements dated `2026-07-01` through `2026-11-24` (Reference Date: `2026-11-24`; live audits executed `2026-11-24`–`2026-11-29`)  
**Status**: **COMPLETED** (All numbers verified and reconciled below; Rule 12 strictly enforced with zero padding)  
**Deliverables**: `startups_master.csv`, `startups_master.json`, `candidates_raw.csv`, `evidence/phase4/startups_audited_all.{json,csv}`, `evidence/phase5/phase5_selection_summary.json`, `evidence/phase6/{sample_15,verification_results,tool_receipt,final_credits}.json`, `run_log.jsonl`, `problems.md`, `state/`, `screenshots/`

---

## 1. End-to-End Pipeline Funnel & Reconciliation

| Phase | Metric | Count | Reconciliation |
| --- | --- | ---: | --- |
| **Phase 1** | Raw candidates collected (`candidates_raw.csv` & `state/queue.csv`) | **392** | Deduplicated across 60+ search/Fireround queries |
| **Phase 2** | Screened candidates (`evidence/phase2/all_screened.json`) | **392** | `122 VERIFIED + 270 REJECTED = 392` |
| Phase 2 | Verified pool (`evidence/phase2/verified_pool.json`) | **122** | `A: 12, B: 3, C: 104, D: 3` |
| Phase 2 | Rejected / dropped | **270** | `115` F6S no funding/revenue · `61` Moonshot 2026 exhibitors w/o funding · `41` dated `< 2026-07-01` · `25` Series A+/mature · `1` non-Nigerian HQ (`Axmed`) · `27` other unconfirmed/out-of-scope |
| **Phase 3 & 4** | Audited startups (`DONE`) | **121** | `121 DONE + 1 BLOCKED (friendnpal) = 122 VERIFIED` |
| Phase 3 & 4 | Unqualified after marketing audit | **21** | `A: 4, C: 17` (`need_score < 4` or `< 2` signal categories) |
| Phase 3 & 4 | Qualified after marketing audit (`evidence/phase4/startups_audited_all.json`) | **100** | `A: 8, B: 3, C: 86, D: 3` (`100 + 21 = 121`) |
| **Phase 5** | Excluded by uniqueness & industry rules (`evidence/phase5/phase5_selection_summary.json`) | **18** | `3` same core product/customer (`sproutly`, `electrify-microgrid-limited`, `useazza`) + `15` `> 8/industry` cap (`11` EdTech, `3` FinTech, `1` Clean Energy) |
| **Phase 5 (Final)** | **Final Delivered Startups (`startups_master.csv` & `startups_master.json`)** | **82** | `100 qualified - 18 excluded = 82` |

**Why Final Count Is 82 (Rule 12 Non-Padding)**:  
Although the initial brief targeted 100–120 startups, after running 60+ additional Phase 1/2 searches only `122` Nigerian early-stage companies had verifiable `2026-07-01..2026-11-24` funding or qualifying Tier D commercial traction (`392` screened, `270` rejected). Following full marketing audits (`121 DONE`, `1 BLOCKED`), `100` qualified (`need_score >= 4` and `>= 2` signal categories). Applying Phase 5's mandatory uniqueness rules (at most 8 per industry and no two startups with the same core product for the same customer) eliminated `18` qualified startups (`3` core-product duplicates and `15` industry-cap overflows in EdTech, FinTech, and Clean Energy), leaving **82 unique, verified, high-need startups**. In strict compliance with `PROMPT.md` Rule 12, standards were never lowered and no entries were invented to reach 100.

---

## 2. Final 82 Breakdown by Tier & Primary Industry

### Count by Tier
| Tier | Definition | Final Count | Share |
| --- | --- | ---: | ---: |
| **A** | Pre-seed announced `2026-07-01..2026-11-24` | **8** | 9.8% |
| **B** | Seed round announced `2026-07-01..2026-11-24` | **3** | 3.7% |
| **C** | Angel / funded accelerator / grant / prize / early climate debt in window | **68** | 82.9% |
| **D** | Bootstrapped 2025–2026 launch with verified revenue/paying customers (max 15 allowed) | **3** | 3.7% |
| **Total** | | **82** | **100.0%** |

### Count by Primary Industry (29 Industries, Max = 8)
| Primary Industry | Count | Primary Industry | Count |
| --- | ---: | --- | ---: |
| AgriTech | 8 | Climate & Carbon Removal | 1 |
| Clean Energy | 8 | Cloud Infrastructure | 1 |
| EdTech | 8 | ConTech | 1 |
| FinTech | 8 | Consumer Goods | 1 |
| AI | 6 | Cybersecurity | 1 |
| HealthTech | 6 | Deep Tech | 1 |
| Gaming | 4 | Defense Tech | 1 |
| Circular Economy | 3 | FashionTech | 1 |
| Creator & Consumer | 3 | Green IT | 1 |
| E-Commerce & RetailTech | 3 | LegalTech | 1 |
| HR Tech | 3 | Marine Robotics | 1 |
| Logistics & Mobility | 3 | Regtech | 1 |
| Accessibility Tech | 2 | Robotics & Mechatronics | 1 |
| Food & Beverage | 2 | Web3 | 1 |
| B2B SaaS | 1 | **Total (29 industries)** | **82** |

---

## 3. Script-Generated Tool Receipt (`run_log.jsonl`)

Computed programmatically from line 1 to line 1,369 of `run_log.jsonl` via `tools/compute_receipt.py` (saved in `evidence/phase6/tool_receipt.json`):

```json
{
  "total_log_lines": 1369,
  "counts_by_tool": {
    "alexandria": 7,
    "credit_usage": 37,
    "interact": 75,
    "interact_stop": 75,
    "scrape": 931,
    "search": 244
  },
  "counts_by_outcome": {
    "blocked": 44,
    "error": 14,
    "ok": 1311
  },
  "outcomes_by_tool": {
    "alexandria": { "ok": 7 },
    "credit_usage": { "ok": 37 },
    "interact": { "ok": 75 },
    "interact_stop": { "ok": 75 },
    "scrape": { "ok": 892, "blocked": 26, "error": 13 },
    "search": { "ok": 225, "blocked": 18, "error": 1 }
  },
  "credits_by_tool": {
    "alexandria": 35,
    "scrape": 911,
    "search": 514
  },
  "total_logged_credits_used": 1460,
  "calls_with_null_credits": 245,
  "interact_sessions_distinct_started": 75,
  "interact_sessions_distinct_stopped": 75,
  "interact_stop_calls_total": 75,
  "unstopped_interact_session_ids": [],
  "error_count": 14,
  "blocked_count": 44
}
```

### Credit Usage Summary
- **Explicitly Logged Credits (`run_log.jsonl`)**: **1,460** (`search`: 514, `scrape`: 911, `alexandria`: 35). Note: `credit_usage` (37), `interact` (75), `interact_stop` (75), and blocked/errored API calls (58) record `credits: null` per Firecrawl v2 response format (`calls_with_null_credits = 245`).
- **Final Active API Key Balance (`evidence/phase6/final_credits.json`, 2026-11-29)**: **`71` remainingCredits** out of `1,000` planCredits on active Key #1 (`billingPeriodStart: 2026-11-15T17:24:18.929Z`, `billingPeriodEnd: 2026-12-15T17:24:18.929Z`; 4 comma-separated keys configured in gitignored `.env`, `.fc_key_idx = 0`).
- **Open Interact Sessions**: **`0`** (`75` distinct sessions started, `75` distinct sessions stopped; `unstopped_interact_session_ids: []`).

---

## 4. Phase 6 Verification Sample Results (n = 15)

- **Sampling Method & Deterministic PRNG Seed**: `python3 tools/phase6_sample.py` using `random.Random(20261129).sample(rows, 15)` over the 82 final rows (`evidence/phase6/sample_15.json`).
- **Procedure**: Re-scraped every sampled startup's primary `funding_sources` URL via Firecrawl `scrape` (`tools/phase6_rescrape_funding.ts` -> `evidence/phase6/verify_<slug>.{json,md}`), verified IG screenshot files on disk (or `NO_IG_FOUND` / `NOT_FOUND` parity), and recomputed IG gap medians and `need_score` flag arithmetic (`tools/phase6_verify_all.py`).

### Findings & Failure Rate
- **Pre-Fix Initial Audit**:
  - Substantive funding verification failures (round type, amount, announcement date): **0 / 15 (0.0%)** (`15/15` primary URLs returned HTTP 200 and matched recorded funding metadata; for `nexa-ai`, text confirmed `"N20 million"`).
  - Screenshot existence/non-emptiness failures: **0 / 15 (0.0%)** (all `OK` profiles—`navidyn`, `rigo`, `godash`, `nexa-ai`—verified non-empty PNGs on disk).
  - Date-math & `need_score` sum failures: **0 / 15 (0.0%)**.
  - **Schema/Formatting Discrepancies Found**: **3 / 15 (20.0%)**:
    1. `airsmat`: legacy `ig_status: "HTTP_404 (Exchange record not found on footer Instagram URL)"` and `ig_screenshot_path: "NONE"` instead of `"NO_IG_FOUND"` / `"NOT_FOUND"`.
    2. `trade-lenda`: legacy `ig_screenshot_path: "NONE"` instead of `"NOT_FOUND"`.
    3. `rigo`: `ig_post_1..5` stored as legacy summary strings rather than structured `IgPostInfo` JSON objects.
  - Across the full 82-row dataset, the same full-table audit caught two additional legacy formatting rows (`codar-tech-africa` `HTTP_404...` `ig_status` and `flezpay` string `ig_post_1..5`).
- **Remediation & Post-Fix Verification**:  
  Ran `tools/phase6_fix_rows.py` (updating both `startups_master.{json,csv}` and `evidence/phase4/startups_audited_all.{json,csv}`, and logging `airsmat` 404 in `problems.md`), using exact already-saved Firecrawl evidence (`evidence/phase4/{rigo,flezpay}_ig_scrape.md`).  
  **Post-Fix Result (`evidence/phase6/verification_results.json`)**: **15 / 15 Passed, 0 Failed (`0.0%` failure rate)**.

| # | Slug | Tier | Round / Amount / Date | Funding Re-Scrape | Screenshot Check | Date & Score Math | Post-Fix |
| --- | --- | :---: | --- | --- | --- | --- | :---: |
| 1 | `zendtrax` | A | Pre-seed (MARL) · $50K · 2026-10-21 | PASS (HTTP 200, 5,025ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 2 | `airsmat` | C | Catalytic Early Fin. · $150K · 2026-09-03 | PASS (HTTP 200, 6,618ch) | PASS (fixed -> `NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 3 | `vantrace` | C | iDICE Growth Lab Equity · $100K · 2026-11-19 | PASS (HTTP 200, 4,541ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 4 | `navidyn` | C | TC Battlefield 3rd · $2.5K · 2026-10-30 | PASS (HTTP 200, 4,445ch) | PASS (`104,299 B`) | PASS (`med=173`, `s=7`) | **PASS** |
| 5 | `fuelventa` | A | Pre-seed · $45K ($44.7K) · 2026-11-03 | PASS (HTTP 200, 14,712ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=4`) | **PASS** |
| 6 | `gazuntype` | C | Google Play Indie Games Fund · Undisclosed · 2026-10-28 | PASS (HTTP 200, 5,241ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 7 | `agrosavvy-consult` | C | NiYA-Cascador Grant · NGN 5M · 2026-11-10 | PASS (HTTP 200, 23,027ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 8 | `rigo` | C | Renew EmFi Top 15 · Undisclosed · 2026-07-09 | PASS (HTTP 200, 9,129ch) | PASS (`247,700 B`) | PASS (structured `IgPostInfo`, `med=1.5`, `s=4`) | **PASS** |
| 9 | `trade-lenda` | C | Catalytic Early Fin. · $300K · 2026-09-03 | PASS (HTTP 200, 6,299ch) | PASS (fixed -> `NOT_FOUND`) | PASS (`s=7`) | **PASS** |
| 10 | `blockops` | A | Pre-seed (Antler) · $250K · 2026-08-12 | PASS (HTTP 200, 5,752ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |
| 11 | `terra-industries` | B | Seed extension · $18M ($52M total) · 2026-08-17 | PASS (HTTP 200, 5,969ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=4`) | **PASS** |
| 12 | `godash` | C | iDICE Growth Lab Equity · $100K · 2026-11-19 | PASS (HTTP 200, 4,503ch) | PASS (`180,197 B`) | PASS (`med=0`, `s=5`) | **PASS** |
| 13 | `nexa-ai` | C | Wema Hackaholics 7.0 · NGN 20M · 2026-11-06 | PASS (HTTP 200, 25,494ch) | PASS (`276,015 B`) | PASS (`med=40`, `s=7`) | **PASS** |
| 14 | `aeon` | A | Pre-seed · $1M ($2M ext.) · 2026-09-18 | PASS (HTTP 200, 6,508ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=4`) | **PASS** |
| 15 | `odnaworld` | C | Her Startup Cohort 2 · Undisclosed RBF · 2026-11-23 | PASS (HTTP 200, 15,630ch) | PASS (`NO_IG_FOUND`/`NOT_FOUND`) | PASS (`s=6`) | **PASS** |

---

## 5. Deviations, Blocked Items & Operational Notes

1. **Final Count (82 vs 100–120)**: Enforced `PROMPT.md` Rule 12 ("Do not pad"). Only `122` Nigerian early-stage companies passed Phase 2 funding verification, yielding `100` qualified after Phase 4 audits and `82` unique startups after Phase 5 deduplication (`3` core-product duplicates) and `<= 8`-per-industry caps (`15` excluded across EdTech/FinTech/Clean Energy).
2. **Blocked Item (`friendnpal`)**: FriendnPal (`evidence/phase3/friendnpal_home.json`) failed Firecrawl scrape with HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` across all browser/index engines and remains `BLOCKED` in `state/queue.csv` and `problems.md` (`1` of `122` verified startups not audited).
3. **Partial Block (`peoplepulse` `/careers`)**: `https://www.peoplepulseafrica.com/careers` returned HTTP 500 `SCRAPE_ALL_ENGINES_FAILED` (`evidence/phase3/peoplepulse_careers.json`); `hiring_marketing_role` is marked `BLOCKED` and excluded from `need_score` (`score=4` from IG + blog + team).
4. **Execution Date Span (`2026-11-24`–`2026-11-29`)**: Multi-session agent execution spanned `2026-11-24` through `2026-11-29`. Per Phase 3 instructions, `ig_days_since_latest` and `blog_posts_last_90_days` reflect each startup's recorded retrieval date, while funding eligibility strictly enforced the fixed `2026-07-01..2026-11-24` announcement window.
5. **Instagram Anomalies & Edge Cases**:
   - `prodevs` (later excluded as unqualified, `need_score=3`): Interact screenshot hit Instagram's 15+ Restricted profile gate (`screenshots/prodevs_instagram.png`), while Firecrawl Markdown captured the full public profile and 12 dated posts.
   - Broken/missing footer IG links returning HTTP 404 (`talktu`, `codar-tech-africa`, `airsmat`, and `paycashless` mislinking to X) were recorded as `NO_IG_FOUND`.
   - Consultant manual IG handle corrections (`vendy` -> `@usevendyhq`, `useazza` -> `@useazza.hq`) and domain disambiguations (`vendy.ng` -> `myvendy.com`, `shellify.me` rejected -> `NOT_FOUND`, `flipbz.org` -> `ribara.co`, `partners.circle.com` -> `useblinkapp.com`, `accountinghub.ng`, `rigofinance.com`, `aui.ma` rejected -> `NOT_FOUND`, etc.) are permanently documented in `state/decisions.md`.
   - Early `Batch 11–12` `BLOCKED_LOGIN_WALL` legacy rows (`adaptive-atelier`, `deluxe-entertainment-studios`, `come-again-foods`, `harthio`, `hubpharm-africa`, `tryctor`, `eight-medical`, `uwana-energy`, `aktivate`, `cold-hubs`) were completed with Playwright/Firecrawl public-page screenshots and normalized into the current schema during Phase 4 reconciliation (`93aef65`).
6. **API Key Pool**: Four comma-separated Firecrawl API keys were configured in gitignored `.env` and managed via `scripts/fc.ts` automatic key rotation (`.fc_key_idx = 0`). Zero literal keys appear in any tracked file.
