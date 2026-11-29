#!/usr/bin/env python3
"""
Computes the exact tool receipt by reading run_log.jsonl from line 1 to end.
Never by hand.
"""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    log_path = ROOT / "run_log.jsonl"
    lines = [l.strip() for l in log_path.read_text(encoding="utf-8").splitlines() if l.strip()]

    tool_counts: Counter[str] = Counter()
    outcome_counts: Counter[str] = Counter()
    outcome_by_tool: dict[str, Counter[str]] = {}
    credits_by_tool: dict[str, int] = {}
    errors: list[dict] = []
    blocked_calls: list[dict] = []

    interact_started_scrape_ids: set[str] = set()
    interact_stopped_scrape_ids: set[str] = set()
    total_logged_credits = 0
    null_credits_calls = 0

    for idx, line in enumerate(lines, 1):
        rec = json.loads(line)
        tool = rec.get("tool", "unknown")
        outcome = rec.get("outcome", "unknown")
        credits = rec.get("credits")
        scrape_id = rec.get("scrape_id")

        tool_counts[tool] += 1
        outcome_counts[outcome] += 1
        outcome_by_tool.setdefault(tool, Counter())[outcome] += 1

        if isinstance(credits, (int, float)):
            total_logged_credits += credits
            credits_by_tool[tool] = credits_by_tool.get(tool, 0) + credits
        else:
            null_credits_calls += 1

        if tool == "interact" and scrape_id:
            interact_started_scrape_ids.add(scrape_id)
        elif tool == "interact_stop" and scrape_id:
            interact_stopped_scrape_ids.add(scrape_id)

        if outcome == "error":
            errors.append({
                "line": idx,
                "timestamp": rec.get("timestamp"),
                "tool": tool,
                "exact_input": rec.get("exact_input"),
                "raw_output_path": rec.get("raw_output_path"),
            })
        elif outcome == "blocked":
            blocked_calls.append({
                "line": idx,
                "timestamp": rec.get("timestamp"),
                "tool": tool,
                "exact_input": rec.get("exact_input"),
                "raw_output_path": rec.get("raw_output_path"),
            })

    unstopped = sorted(interact_started_scrape_ids - interact_stopped_scrape_ids)

    receipt = {
        "total_log_lines": len(lines),
        "counts_by_tool": dict(sorted(tool_counts.items())),
        "counts_by_outcome": dict(sorted(outcome_counts.items())),
        "outcomes_by_tool": {k: dict(v) for k, v in sorted(outcome_by_tool.items())},
        "credits_by_tool": dict(sorted(credits_by_tool.items())),
        "total_logged_credits_used": total_logged_credits,
        "calls_with_null_credits": null_credits_calls,
        "interact_sessions_distinct_started": len(interact_started_scrape_ids),
        "interact_sessions_distinct_stopped": len(interact_stopped_scrape_ids),
        "interact_stop_calls_total": tool_counts.get("interact_stop", 0),
        "unstopped_interact_session_ids": unstopped,
        "error_count": outcome_counts.get("error", 0),
        "blocked_count": outcome_counts.get("blocked", 0),
        "errors_sample_first_20": errors[:20],
        "blocked_calls": blocked_calls,
    }

    p6_dir = ROOT / "evidence" / "phase6"
    p6_dir.mkdir(parents=True, exist_ok=True)
    (p6_dir / "tool_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
