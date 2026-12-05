# Agent Session Cost Ledger CLI - STATUS

## What Was Built

A Python CLI tool to track AI coding tool usage and quota from JSON logs. The tool:
- Parses JSON logs from GitHub Copilot Free, Continue (free tier), and Sourcegraph Cody Free
- Aggregates usage by day (requests, tokens, prompt tokens, completion tokens)
- Calculates remaining quota based on tool-specific daily limits
- Provides visual status indicators (🟢 LOW, 🟡 OK, 🟠 WARNING, 🔴 CRITICAL)
- Outputs in multiple formats: table (default), JSON, CSV

## How to Run

### Installation

```bash
pip install -e .
```

### Usage

```bash
# Basic usage - parse log files and display daily usage table
agent-session-cost-ledger logs/*.json

# Specify tool explicitly
agent-session-cost-ledger --tool github_copilot_free logs/*.json

# Output in JSON format for scripting
agent-session-cost-ledger --format json logs/*.json

# Output in CSV format for spreadsheets
agent-session-cost-ledger --format csv logs/*.json

# Use custom quota configuration
agent-session-cost-ledger --quota quota.json logs/*.json
```

### Exit Codes

- `0` - Success, quota is healthy (< 70% used)
- `1` - Warning: quota usage at 70-89%
- `2` - Critical: quota usage at 90%+

## Verification Results

All tests pass:

```
============================= test session starts ==============================
17 passed in 0.32s
```

- ✅ Parser tests: GitHub Copilot, Continue, and Cody log formats
- ✅ Aggregator tests: Daily aggregation, remaining quota calculation, report formatting
- ✅ CLI tests: Help output, all three tools, JSON/CSV output, missing file handling, empty file handling

## Known Gaps

- Token quota limits are optional (many tools don't enforce strict token limits); some tools show "N/A" when tokens limit is not configured
- Continue tool parsing estimates token count (4 chars ≈ 1 token) since logs may not include actual token counts
- No support for custom date range filtering (only processes all entries in given files)
- No support for cumulative quota tracking across multiple months (only daily aggregation)

## Author

**Asdale Dynamics, LLC**  
AI education, books, and practical tools for beginners.  
Learn more at [dylanasdale.github.io](https://dylanasdale.github.io)

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC
