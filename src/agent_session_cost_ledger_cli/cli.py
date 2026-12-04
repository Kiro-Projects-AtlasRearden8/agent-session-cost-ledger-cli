"""Command-line interface for Agent Session Cost Ledger."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from .parser import parse_log_file
from .aggregator import aggregate_by_day, format_daily_report

DEFAULT_QUOTA = {
    "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": None},
    "continue_free": {"requests_per_day": 100, "tokens_per_day": None},
    "sourcegraph_cody_free": {"requests_per_day": 50, "tokens_per_day": None},
}

VALID_TOOLS = list(DEFAULT_QUOTA.keys())


def load_quota_config(config_path: str) -> dict:
    """Load custom quota configuration from JSON file."""
    if not Path(config_path).exists():
        return DEFAULT_QUOTA
    with open(config_path) as f:
        custom = json.load(f)
    # Merge with defaults
    result = DEFAULT_QUOTA.copy()
    for tool, config in custom.items():
        if tool in result:
            result[tool].update(config)
        else:
            result[tool] = config
    return result


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="agent-session-cost-ledger",
        description="Track AI coding tool usage and quota from JSON logs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  agent-session-cost-ledger logs/*.json
  agent-session-cost-ledger --tool github_copilot_free logs/*.json
  agent-session-cost-ledger --quota quota.json logs/*.json
""",
    )
    parser.add_argument(
        "files",
        nargs="+",
        type=str,
        help="JSON log files to process",
    )
    parser.add_argument(
        "--tool",
        choices=VALID_TOOLS,
        default=None,
        help="Tool to track (auto-detects from logs if not specified)",
    )
    parser.add_argument(
        "--quota",
        type=str,
        default=None,
        help="Path to custom quota configuration JSON file",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path (defaults to stdout)",
    )
    parser.add_argument(
        "--format",
        choices=["table", "json", "csv"],
        default="table",
        help="Output format",
    )

    args = parser.parse_args()

    # Parse all files
    all_entries = []
    detected_tool = None
    for file_path in args.files:
        path = Path(file_path)
        if not path.exists():
            print(f"Error: File not found: {file_path}", file=sys.stderr)
            sys.exit(1)
        entries, tool = parse_log_file(path)
        all_entries.extend(entries)
        if detected_tool is None:
            detected_tool = tool

    if not all_entries:
        print("No valid entries found in the provided files.", file=sys.stderr)
        sys.exit(0)

    # Determine tool to use
    tool = args.tool or detected_tool
    if tool is None:
        print(
            "Error: Could not detect tool type. Use --tool to specify one of: "
            + ", ".join(VALID_TOOLS),
            file=sys.stderr,
        )
        sys.exit(1)

    # Aggregate by day
    daily_data = aggregate_by_day(all_entries)

    # Load quota config
    quota_config = load_quota_config(args.quota) if args.quota else DEFAULT_QUOTA

    # Generate report
    report = format_daily_report(daily_data, tool, quota_config)

    # Output
    output = sys.stdout
    if args.output:
        output = open(args.output, "w")

    try:
        if args.format == "json":
            output.write(json.dumps(report, indent=2))
        elif args.format == "csv":
            output.write("date,requests,tokens,requests_remaining,tokens_remaining\n")
            for day_data in report["daily"]:
                output.write(
                    f"{day_data['date']},{day_data['requests']},{day_data.get('tokens', 'N/A')},"
                    f"{day_data.get('requests_remaining', 'N/A')},{day_data.get('tokens_remaining', 'N/A')}\n"
                )
        else:  # table
            output.write(report["table"])
    finally:
        if output != sys.stdout:
            output.close()

    # Return exit code based on quota status
    if report["status"] == "warning":
        sys.exit(1)
    elif report["status"] == "critical":
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()