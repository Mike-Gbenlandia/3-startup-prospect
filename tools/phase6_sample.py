#!/usr/bin/env python3
"""
Phase 6 Step 1: Select 15 random rows with recorded seed 20261129,
verify screenshot files and date/score math locally, and write sample_15.json.
"""

import json
import os
import random
import re
import statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = 20261129


def parse_date(s: str):
    if not s or s in ("NOT_FOUND", "BLOCKED") or str(s).startswith("BLOCKED"):
        return None
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", str(s).strip())
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y-%m-%d").date()


def extract_urls(s: str) -> list[str]:
    return re.findall(r"https?://[^\s;,|\)\]]+", str(s or ""))


def main() -> None:
    rows = json.loads((ROOT / "startups_master.json").read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    sampled = rng.sample(rows, 15)

    out_items = []
    for r in sampled:
        urls = extract_urls(r.get("funding_sources", ""))
        primary_url = urls[0] if urls else "NOT_FOUND"

        # Screenshot check
        ss_path = r.get("ig_screenshot_path", "NOT_FOUND")
        ig_status = r.get("ig_status", "")
        if ss_path and ss_path != "NOT_FOUND" and not str(ss_path).startswith("BLOCKED"):
            full_ss = ROOT / ss_path
            ss_exists = full_ss.exists()
            ss_size = full_ss.stat().st_size if ss_exists else 0
            ss_ok = ss_exists and ss_size > 0
        else:
            # Expect NO_IG_FOUND or BLOCKED when screenshot is NOT_FOUND
            ss_exists = False
            ss_size = 0
            ss_ok = ig_status == "NO_IG_FOUND" or str(ig_status).startswith("BLOCKED")

        # IG post date math check
        posts = []
        for k in ("ig_post_1", "ig_post_2", "ig_post_3", "ig_post_4", "ig_post_5"):
            p = r.get(k)
            if isinstance(p, dict):
                d = parse_date(p.get("absolute_date", ""))
                if d:
                    posts.append(d)

        computed_gaps = []
        computed_median = None
        computed_max_gap = None
        computed_min_gap = None
        if len(posts) >= 2:
            for i in range(len(posts) - 1):
                computed_gaps.append((posts[i] - posts[i + 1]).days)
            computed_median = statistics.median(computed_gaps)
            computed_max_gap = max(computed_gaps)
            computed_min_gap = min(computed_gaps)

        recorded_med = r.get("ig_median_gap_days")
        median_match = True
        if computed_median is not None and isinstance(recorded_med, (int, float)):
            median_match = abs(float(computed_median) - float(recorded_med)) <= 0.5
        elif computed_median is None and recorded_med == "NOT_FOUND":
            median_match = True

        # Need score flag sum check
        flag_weights = {
            "IG_STALE_30D": 2,
            "IG_STALE_14D": 1,
            "NO_IG_FOUND": 2,
            "IG_MEDIAN_GAP_14D": 2,
            "IG_MEDIAN_GAP_7D": 1,
            "IG_IRREGULAR_GAP": 1,
            "NO_OR_STALE_BLOG_90D": 2,
            "NO_MARKETING_TITLE_ON_TEAM": 2,
            "HIRING_MARKETING_ROLE": 1,
        }
        flags = [f.strip() for f in str(r.get("score_flags", "")).split(",") if f.strip() and f.strip() != "NONE"]
        # Normalize any shorthand flags if present cleanly for display
        score_sum = sum(flag_weights.get(f, 0) for f in flags)
        score_match = score_sum == int(r.get("need_score", -1))

        out_items.append({
            "slug": r["slug"],
            "name": r["name"],
            "tier": r["tier"],
            "round_type": r["round_type"],
            "amount": r["amount"],
            "funding_date": r["funding_date"],
            "funding_sources": r["funding_sources"],
            "primary_funding_url": primary_url,
            "backup_funding_urls": urls[1:],
            "ig_status": ig_status,
            "ig_screenshot_path": ss_path,
            "screenshot_exists": ss_exists,
            "screenshot_bytes": ss_size,
            "screenshot_check_ok": ss_ok,
            "ig_post_dates": [d.isoformat() for d in posts],
            "ig_days_since_latest": r.get("ig_days_since_latest"),
            "computed_gaps_days": computed_gaps,
            "computed_median_gap_days": computed_median,
            "recorded_median_gap_days": recorded_med,
            "median_match": median_match,
            "blog_last_post_date": r.get("blog_last_post_date"),
            "blog_posts_last_90_days": r.get("blog_posts_last_90_days"),
            "score_flags": flags,
            "computed_score_sum": score_sum,
            "recorded_need_score": r.get("need_score"),
            "score_match": score_match,
        })

    out = {
        "seed": SEED,
        "population_size": len(rows),
        "sample_size": len(out_items),
        "samples": out_items,
    }
    p6 = ROOT / "evidence" / "phase6"
    p6.mkdir(parents=True, exist_ok=True)
    (p6 / "sample_15.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    for i, item in enumerate(out_items, 1):
        print(
            f"{i:2d}. {item['slug']} | {item['tier']} | {item['round_type']} | {item['amount']} | {item['funding_date']} | "
            f"ss_ok={item['screenshot_check_ok']} ({item['screenshot_bytes']}B) | med_ok={item['median_match']} | score_ok={item['score_match']} | {item['primary_funding_url']}"
        )


if __name__ == "__main__":
    main()
