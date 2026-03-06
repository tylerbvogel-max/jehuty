#!/usr/bin/env python3
"""
Analyze response time baseline from jehuty_response_times.log

Action Spec: Caching Strategy Decision
Purpose: Calculate average + 95th percentile response times per endpoint
Usage: python analyze_baseline.py [--log-file PATH] [--output-file PATH]

Output: JSON file with baseline statistics and escalation decision
"""

import json
import re
import sys
from pathlib import Path
from statistics import mean, quantiles
from datetime import datetime
from collections import defaultdict


def parse_log_line(line: str) -> dict | None:
    """Parse a response_timer log line.

    Expected format:
    2026-02-26 14:16:50,163 - jehuty.response_timer - INFO - endpoint=/agents/roles/ method=GET response_time_ms=7.82 status=200 timestamp=1772137010
    """
    if "jehuty.response_timer" not in line:
        return None

    # Extract fields using regex
    match = re.search(
        r"endpoint=([^\s]+)\s+method=(\w+)\s+response_time_ms=([\d.]+)\s+status=(\d+)\s+timestamp=(\d+)",
        line
    )
    if not match:
        return None

    endpoint, method, response_ms, status, timestamp = match.groups()
    return {
        "endpoint": endpoint,
        "method": method,
        "response_ms": float(response_ms),
        "status": int(status),
        "timestamp": int(timestamp),
    }


def analyze_log_file(log_file: str) -> dict:
    """Analyze log file and return baseline statistics."""

    # Collect all response times per endpoint
    endpoint_data = defaultdict(list)

    try:
        with open(log_file, "r") as f:
            for line in f:
                parsed = parse_log_line(line)
                if parsed:
                    endpoint_data[parsed["endpoint"]].append(parsed["response_ms"])
    except FileNotFoundError:
        print(f"❌ Log file not found: {log_file}")
        sys.exit(1)

    if not endpoint_data:
        print("❌ No response timer entries found in log file")
        sys.exit(1)

    # Calculate statistics per endpoint
    results = {}
    for endpoint, response_times in sorted(endpoint_data.items()):
        response_times.sort()

        if len(response_times) == 0:
            continue

        avg = mean(response_times)

        # Calculate 95th percentile
        if len(response_times) == 1:
            p95 = response_times[0]
        else:
            p95 = quantiles(response_times, n=20)[18]  # 19/20 = 95th percentile

        results[endpoint] = {
            "count": len(response_times),
            "min_ms": min(response_times),
            "max_ms": max(response_times),
            "avg_ms": round(avg, 2),
            "p95_ms": round(p95, 2),
        }

    return results


def check_gate(results: dict, threshold_ms: float = 150.0) -> tuple[bool, str]:
    """Check if Day 1 baseline gate passes.

    Gate: If ANY infrastructure endpoint 95th% > 150ms, escalate.
    Excludes /chat endpoints (LLM API calls — latency is external, not ours).
    Returns: (passed, message)
    """
    # Chat endpoints invoke Claude API — their latency is expected (seconds, not ms)
    EXCLUDED_PATTERNS = ["/chat"]

    violations = []
    excluded = []
    for endpoint, stats in results.items():
        if any(p in endpoint for p in EXCLUDED_PATTERNS):
            excluded.append(f"  {endpoint}: 95th% = {stats['p95_ms']}ms (excluded — LLM API call)")
            continue
        if stats["p95_ms"] > threshold_ms:
            violations.append(
                f"  {endpoint}: 95th% = {stats['p95_ms']}ms (threshold: {threshold_ms}ms)"
            )

    if violations:
        message = (
            f"❌ DAY 1 BASELINE GATE FAILED\n\n"
            f"One or more infrastructure endpoints exceeded 150ms at 95th percentile:\n"
            + "\n".join(violations) +
            f"\n\n"
            f"⚠️  ACTION REQUIRED:\n"
            f"  1. Escalate to Anubis (CTO) immediately with this data\n"
            f"  2. PAUSE Phase 2 development\n"
            f"  3. Investigate MVP architecture issue\n"
            f"  4. Fix baseline issue before proceeding\n"
            f"  5. Re-run baseline measurement once fixed\n"
        )
        if excluded:
            message += f"\nExcluded from gate (external API calls):\n" + "\n".join(excluded) + "\n"
        return False, message
    else:
        message = (
            f"✅ DAY 1 BASELINE GATE PASSED\n\n"
            f"All infrastructure endpoints within acceptable range (<{threshold_ms}ms at 95th percentile).\n"
            f"Proceeding with development.\n"
        )
        if excluded:
            message += f"\nExcluded from gate (external API calls):\n" + "\n".join(excluded) + "\n"
        return True, message


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--log-file",
        default="/tmp/jehuty_response_times.log",
        help="Path to response times log file",
    )
    parser.add_argument(
        "--output-file",
        default="/tmp/jehuty_baseline.json",
        help="Path to write baseline results JSON",
    )
    parser.add_argument(
        "--print-report",
        action="store_true",
        help="Print human-readable report to stdout",
    )
    args = parser.parse_args()

    # Analyze
    results = analyze_log_file(args.log_file)

    # Check gate
    gate_passed, gate_message = check_gate(results)

    # Write JSON output
    output = {
        "timestamp": datetime.utcnow().isoformat(),
        "log_file": args.log_file,
        "gate_passed": gate_passed,
        "gate_message": gate_message,
        "endpoints": results,
    }

    Path(args.output_file).write_text(json.dumps(output, indent=2))
    print(f"✅ Baseline written to: {args.output_file}")

    if args.print_report:
        print("\n" + "="*70)
        print("JEHUTY API BASELINE MEASUREMENT — Day 1")
        print("="*70)
        print()

        for endpoint, stats in sorted(results.items()):
            print(f"📊 {endpoint}")
            print(f"   Samples: {stats['count']:,}")
            print(f"   Min:     {stats['min_ms']:>8.2f}ms")
            print(f"   Avg:     {stats['avg_ms']:>8.2f}ms")
            print(f"   95th%:   {stats['p95_ms']:>8.2f}ms  {'✅' if stats['p95_ms'] <= 150 else '❌'}")
            print(f"   Max:     {stats['max_ms']:>8.2f}ms")
            print()

        print("-"*70)
        print(gate_message)
        print("="*70)

    sys.exit(0 if gate_passed else 1)


if __name__ == "__main__":
    main()
