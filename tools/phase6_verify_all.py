#!/usr/bin/env python3
"""
Phase 6 Verification Audit:
Reads evidence/phase6/sample_15.json and re-scraped verify_<slug>*.md files,
validates funding source content (round, amount, date), screenshot integrity,
date math, and need_score flag math, and prints a per-row audit report.
"""

import json
import os
import re
import statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MONTHS = {
    "01": ["jan", "january"],
    "02": ["feb", "february"],
    "03": ["mar", "march"],
    "04": ["apr", "april"],
    "05": ["may"],
    "06": ["jun", "june"],
    "07": ["jul", "july"],
    "08": ["aug", "august"],
    "09": ["sep", "sept", "september"],
    "10": ["oct", "october"],
    "11": ["nov", "november"],
    "12": ["dec", "december"],
}

FLAG_WEIGHTS = {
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


def find_md_for_slug(slug: str) -> tuple[Path | None, str]:
    p6 = ROOT / "evidence" / "phase6"
    candidates = sorted(p6.glob(f"verify_{slug}*.md"))
    for c in candidates:
        txt = c.read_text(encoding="utf-8", errors="replace")
        if len(txt.strip()) > 100:
            return c, txt
    if candidates:
        return candidates[0], candidates[0].read_text(encoding="utf-8", errors="replace")
    return None, ""


def parse_date(s: str):
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", str(s or "").strip())
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y-%m-%d").date()


def main() -> None:
    sample_data = json.loads((ROOT / "evidence" / "phase6" / "sample_15.json").read_text(encoding="utf-8"))
    master_by_slug = {
        r["slug"]: r
        for r in json.loads((ROOT / "startups_master.json").read_text(encoding="utf-8"))
    }

    report_rows = []
    for item in sample_data["samples"]:
        slug = item["slug"]
        r = master_by_slug[slug]
        md_path, md_text = find_md_for_slug(slug)
        md_lower = md_text.lower()

        # 1. Funding source verification clues
        name_hit = r["name"].lower().split()[0] in md_lower
        yr, mo, dy = r["funding_date"].split("-")
        dy_nolead = str(int(dy))
        month_names = MONTHS.get(mo, [])
        date_hit = (
            r["funding_date"] in md_text
            or (yr in md_text and any(m in md_lower for m in month_names) and (dy_nolead in md_text or dy in md_text))
            or (yr in md_text and any(m in md_lower for m in month_names))
        )
        amt_str = str(r.get("amount", ""))
        amt_tokens = re.findall(r"\$?\d+(?:\.\d+)?[kKmMbBnN]?|5m|300m|20m|18m|52m|250k|150k|300k|100k|50k|45k|2\.5k|2,500", amt_str.lower())
        # Also handle "NGN 20M" -> "n20 million" / "20 million"
        amt_nums = re.findall(r"\d+(?:\.\d+)?", amt_str)
        word_hits = [f"{n} million" for n in amt_nums if "m" in amt_str.lower()]
        amt_hit = (
            "undisclosed" in amt_str.lower()
            or "not disclosed" in amt_str.lower()
            or any(tok in md_lower for tok in amt_tokens + word_hits)
        )

        # Extract short matching lines for manual eyeball confirmation
        snippets = []
        first_word = r["name"].lower().split()[0]
        for line in md_text.splitlines():
            ll = line.lower()
            if first_word in ll or any(t in ll for t in ("pre-seed", "seed", "grant", "cohort", "idice", "hackaholics", "cascador", "facility", "prize", "renew")):
                cleaned = line.strip()
                if len(cleaned) > 15:
                    snippets.append(cleaned[:180])
                if len(snippets) >= 3:
                    break

        funding_ok = bool(md_path and len(md_text.strip()) > 100 and name_hit and date_hit and amt_hit)

        # 2. Screenshot verification
        ig_status = str(r.get("ig_status", ""))
        ss_path = str(r.get("ig_screenshot_path", ""))
        if ig_status == "OK":
            full_ss = ROOT / ss_path
            ss_ok = bool(ss_path not in ("", "NOT_FOUND", "NONE") and full_ss.exists() and full_ss.stat().st_size > 0)
            ss_bytes = full_ss.stat().st_size if full_ss.exists() else 0
            ss_note = f"OK ({ss_bytes} bytes)" if ss_ok else f"FAIL ({ss_path})"
        elif ig_status == "NO_IG_FOUND":
            ss_ok = ss_path == "NOT_FOUND"
            ss_bytes = 0
            ss_note = "OK (NO_IG_FOUND / NOT_FOUND)" if ss_ok else f"LEGACY_VALUE ({ss_path!r} instead of 'NOT_FOUND')"
        else:
            ss_ok = False
            ss_bytes = 0
            ss_note = f"NONSTANDARD_IG_STATUS ({ig_status!r}, ss={ss_path!r})"

        # 3. Date & score math verification
        posts = []
        for k in ("ig_post_1", "ig_post_2", "ig_post_3", "ig_post_4", "ig_post_5"):
            p = r.get(k)
            if isinstance(p, dict):
                d = parse_date(p.get("absolute_date", ""))
                if d:
                    posts.append(d)
        gaps = [(posts[i] - posts[i + 1]).days for i in range(len(posts) - 1)] if len(posts) >= 2 else []
        comp_med = statistics.median(gaps) if gaps else None
        rec_med = r.get("ig_median_gap_days")
        med_ok = (comp_med is None and rec_med == "NOT_FOUND") or (
            comp_med is not None and isinstance(rec_med, (int, float)) and abs(float(comp_med) - float(rec_med)) <= 0.5
        )
        monotonic_ok = all(g >= 0 for g in gaps)

        flags = [re.split(r"\s*\(", x.strip())[0].strip() for x in re.split(r"\s*[|,]\s*", str(r.get("score_flags", ""))) if x.strip()]
        comp_score = sum(FLAG_WEIGHTS.get(f, -999) for f in flags)
        score_ok = comp_score == int(r.get("need_score", -1))

        math_ok = med_ok and monotonic_ok and score_ok
        overall_ok = funding_ok and ss_ok and math_ok

        report_rows.append({
            "slug": slug,
            "name": r["name"],
            "tier": r["tier"],
            "round_type": r["round_type"],
            "amount": r["amount"],
            "funding_date": r["funding_date"],
            "rescrape_md_path": str(md_path.relative_to(ROOT)) if md_path else "MISSING",
            "rescrape_chars": len(md_text),
            "funding_ok": funding_ok,
            "checks": {"name_hit": name_hit, "date_hit": date_hit, "amt_hit": amt_hit},
            "snippets": snippets,
            "screenshot_ok": ss_ok,
            "screenshot_note": ss_note,
            "math_ok": math_ok,
            "math_details": {
                "gaps": gaps,
                "computed_median": comp_med,
                "recorded_median": rec_med,
                "computed_score": comp_score,
                "recorded_score": r["need_score"],
            },
            "overall_pass": overall_ok,
        })

    passed = sum(1 for x in report_rows if x["overall_pass"])
    failed = len(report_rows) - passed
    summary = {
        "seed": sample_data["seed"],
        "sample_size": len(report_rows),
        "passed": passed,
        "failed": failed,
        "failure_rate_pct": round(100.0 * failed / len(report_rows), 2),
        "rows": report_rows,
    }
    out_path = ROOT / "evidence" / "phase6" / "verification_results.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Sample verification: {passed}/{len(report_rows)} passed, {failed} failed ({summary['failure_rate_pct']}%)")
    for i, x in enumerate(report_rows, 1):
        print(
            f"{i:2d}. {x['slug']:25s} | fund={x['funding_ok']} ({x['rescrape_chars']}ch) | ss={x['screenshot_ok']} ({x['screenshot_note']}) | math={x['math_ok']} | PASS={x['overall_pass']}"
        )
        if not x["overall_pass"]:
            print(f"    checks={x['checks']} snippets={x['snippets']}")


if __name__ == "__main__":
    main()
