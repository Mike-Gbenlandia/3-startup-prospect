#!/usr/bin/env python3
"""
Phase 6 remediation script:
Fixes legacy field formatting discovered during the Phase 6 verification audit:
1. trade-lenda: ig_screenshot_path 'NONE' -> 'NOT_FOUND'
2. airsmat: ig_status 'HTTP_404 (...)' -> 'NO_IG_FOUND' (404 noted in problems.md), ig_screenshot_path 'NONE' -> 'NOT_FOUND'
3. codar-tech-africa: ig_status 'HTTP_404 (...)' -> 'NO_IG_FOUND' (404 noted in problems.md)
4. rigo & flezpay: string-typed ig_post_1..5 converted to canonical IgPostInfo objects
   using the exact retrieved data in evidence/phase4/{rigo,flezpay}_ig_scrape.md.

Applies identically to startups_master.json/.csv and evidence/phase4/startups_audited_all.json/.csv.
"""

import json
from pathlib import Path

from phase5_select import write_master_csv

ROOT = Path(__file__).resolve().parent.parent

RIGO_POSTS = {
    "ig_post_1": {
        "raw_timestamp_text": "2026-11-26 (firecrawl markdown)",
        "absolute_date": "2026-11-26",
        "type": "Carousel",
        "url": "https://instagram.com/p/DgNUKaSiMHO",
    },
    "ig_post_2": {
        "raw_timestamp_text": "2026-11-23 (firecrawl markdown)",
        "absolute_date": "2026-11-23",
        "type": "Carousel",
        "url": "https://instagram.com/p/DgFwXtWCFo9",
    },
    "ig_post_3": {
        "raw_timestamp_text": "2026-11-23 (firecrawl markdown)",
        "absolute_date": "2026-11-23",
        "type": "Carousel",
        "url": "https://instagram.com/p/DgFAq52FYzf",
    },
    "ig_post_4": {
        "raw_timestamp_text": "2026-11-20 (firecrawl markdown)",
        "absolute_date": "2026-11-20",
        "type": "Carousel",
        "url": "https://instagram.com/p/Df-BrUFDMCO",
    },
    "ig_post_5": {
        "raw_timestamp_text": "2026-11-20 (firecrawl markdown)",
        "absolute_date": "2026-11-20",
        "type": "Carousel",
        "url": "https://instagram.com/p/Df9z85_jIQg",
    },
}

FLEZPAY_POSTS = {
    "ig_post_1": {
        "raw_timestamp_text": "2026-08-09 (firecrawl markdown)",
        "absolute_date": "2026-08-09",
        "type": "Reel",
        "url": "https://instagram.com/p/Db1LudvEkdp",
    },
    "ig_post_2": {
        "raw_timestamp_text": "2026-08-09 (firecrawl markdown)",
        "absolute_date": "2026-08-09",
        "type": "Photo",
        "url": "https://instagram.com/p/Db1LssEjGv6",
    },
    "ig_post_3": {
        "raw_timestamp_text": "2026-08-09 (firecrawl markdown)",
        "absolute_date": "2026-08-09",
        "type": "Reel",
        "url": "https://instagram.com/p/Db1LejJCj7z",
    },
    "ig_post_4": {
        "raw_timestamp_text": "2026-07-30 (firecrawl markdown)",
        "absolute_date": "2026-07-30",
        "type": "Reel",
        "url": "https://instagram.com/p/Dbbw02GN_w9",
    },
    "ig_post_5": {
        "raw_timestamp_text": "2025-11-03 (firecrawl markdown)",
        "absolute_date": "2025-11-03",
        "type": "Reel",
        "url": "https://instagram.com/p/DQl6SzsjT9o",
    },
}


def patch_dataset(rows: list[dict]) -> int:
    changed = 0
    for r in rows:
        slug = r["slug"]
        if slug == "trade-lenda":
            if r.get("ig_screenshot_path") != "NOT_FOUND":
                r["ig_screenshot_path"] = "NOT_FOUND"
                changed += 1
        elif slug == "airsmat":
            if r.get("ig_status") != "NO_IG_FOUND" or r.get("ig_screenshot_path") != "NOT_FOUND":
                r["ig_status"] = "NO_IG_FOUND"
                r["ig_screenshot_path"] = "NOT_FOUND"
                changed += 1
        elif slug == "codar-tech-africa":
            if r.get("ig_status") != "NO_IG_FOUND":
                r["ig_status"] = "NO_IG_FOUND"
                changed += 1
        elif slug == "rigo":
            for k, v in RIGO_POSTS.items():
                r[k] = v
            r["ig_followers"] = str(r["ig_followers"])
            changed += 1
        elif slug == "flezpay":
            for k, v in FLEZPAY_POSTS.items():
                r[k] = v
            r["ig_followers"] = str(r["ig_followers"])
            changed += 1
    return changed


def main() -> None:
    master_json = ROOT / "startups_master.json"
    master_csv = ROOT / "startups_master.csv"
    master_rows = json.loads(master_json.read_text(encoding="utf-8"))
    c1 = patch_dataset(master_rows)
    master_json.write_text(json.dumps(master_rows, indent=2) + "\n", encoding="utf-8")
    write_master_csv(master_rows, master_csv)

    p4_json = ROOT / "evidence" / "phase4" / "startups_audited_all.json"
    p4_csv = ROOT / "evidence" / "phase4" / "startups_audited_all.csv"
    p4_rows = json.loads(p4_json.read_text(encoding="utf-8"))
    c2 = patch_dataset(p4_rows)
    p4_json.write_text(json.dumps(p4_rows, indent=2) + "\n", encoding="utf-8")
    write_master_csv(p4_rows, p4_csv)

    print(f"Patched {c1} master records and {c2} Phase-4 archive records.")


if __name__ == "__main__":
    main()
