# Agent Session Cost Ledger CLI

Track AI coding tool usage and quota from JSON logs.

A Python CLI that reads exported JSON usage logs from free AI coding CLIs and builds a daily table of requests, tokens and quota remaining so solo builders can see how close they are to free-tier limits.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, books, and practical tools.

## Features

- Parse JSON logs from multiple free AI coding tools:
  - GitHub Copilot Free
  - Continue (free tier)
  - Sourcegraph Cody Free
- Aggregate usage by day
- Track requests, tokens, and remaining quota
- Visual status indicators (green/yellow/orange/red)
- Multiple output formats: table (default), JSON, CSV
- Local-first, no secrets or personal data required

## Usage

### Installation

```bash
# Clone the repository
git clone https://github.com/dylanasdale/agent-session-cost-ledger-cli.git
cd agent-session-cost-ledger-cli

# Install with pip
pip install -e .
```

### Basic Usage

```bash
# Parse log files and display daily usage table
agent-session-cost-ledger logs/*.json

# Specify tool explicitly (auto-detects from logs if not needed)
agent-session-cost-ledger --tool github_copilot_free logs/*.json

# Output in JSON format for scripting
agent-session-cost-ledger --format json logs/*.json

# Output in CSV format for spreadsheets
agent-session-cost-ledger --format csv logs/*.json
```

### Command-Line Options

```
usage: agent-session-cost-ledger [-h] [--tool {github_copilot_free,continue_free,sourcegraph_cody_free}] [--quota QUOTA] [--output OUTPUT] [--format {table,json,csv}] files [files ...]

Track AI coding tool usage and quota from JSON logs

positional arguments:
  files                 JSON log files to process

options:
  -h, --help            show this help message and exit
  --tool {github_copilot_free,continue_free,sourcegraph_cody_free}
                        Tool to track (auto-detects from logs if not specified)
  --quota QUOTA         Path to custom quota configuration JSON file
  --output OUTPUT       Output file path (defaults to stdout)
  --format {table,json,csv}
                        Output format
```

### Example Output

```bash
$ agent-session-cost-ledger logs/github_copilot_*.json

Agent Session Cost Ledger - github_copilot_free
============================================================================

Summary
----------------------------------------
Total days:      3
Total requests:  127
Total tokens:    45680

Daily Usage
------------------------------------------------------------------------------------------
Date       Requests    Tokens      Req. Used   Tok. Used   Status
------------------------------------------------------------------------------------------
2026-01-15        45      15230    90.0%       15.2%       Req:🔴CRITICAL Tok:🟢LOW
2026-01-16        52      18950    104.0%      18.9%       Req:🔴CRITICAL Tok:🟢LOW
2026-01-17        30      11500    60.0%       11.5%       Req:🟡OK       Tok:🟢LOW
------------------------------------------------------------------------------------------

Quota Limits
----------------------------------------
Requests/day: 50
Tokens/day:   100000
```

## Output Status Indicators

- 🟢 **LOW** (< 50% used) - Plenty of quota remaining
- 🟡 **OK** (50-69% used) - Using about half your quota
- 🟠 **WARNING** (70-89% used) - Getting close to your limit
- 🔴 **CRITICAL** (90-100%+ used) - Approaching or exceeded limit

## Quota Configuration

Create a `quota.json` file to customize limits:

```json
{
  "github_copilot_free": {
    "requests_per_day": 50,
    "tokens_per_day": 100000
  },
  "continue_free": {
    "requests_per_day": 100,
    "tokens_per_day": null
  }
}
```

Then use: `agent-session-cost-ledger --quota quota.json logs/*.json`

## Exit Codes

- `0` - Success, quota is healthy
- `1` - Warning: quota usage at 70-89%
- `2` - Critical: quota usage at 90%+

## Supported Log Formats

### GitHub Copilot Free

```json
{
  "entries": [
    {
      "timestamp": "2026-01-15T10:00:00",
      "request": {
        "timestamp": "2026-01-15T10:00:00",
        "metadata": {
          "prompt_tokens": 1000,
          "completion_tokens": 250
        }
      },
      "response": {
        "metadata": {
          "completion_tokens": 250,
          "total_tokens": 1250
        }
      }
    }
  ]
}
```

### Continue (free tier)

```json
[
  {
    "timestamp": "2026-01-15T10:00:00",
    "sessionId": "sess_123",
    "model": "claude-3-5-sonnet",
    "messages": [
      {"role": "user", "content": "Your prompt here"},
      {"role": "assistant", "content": "Response here"}
    ]
  }
]
```

### Sourcegraph Cody Free

```json
[
  {
    "timestamp": "2026-01-15T10:00:00",
    "requestId": "cody_req_123",
    "metadata": {"source": "cody-chat"},
    "request": {"prompt": "Your prompt"},
    "response": {"tokens": 350}
  }
]
```

## License

MIT License — see [LICENSE](LICENSE) for details.

**Copyright (c) 2026 Asdale Dynamics, LLC**

## Author

**Asdale Dynamics, LLC**  
AI education, books, and practical tools for beginners.  
Learn more at [dylanasdale.github.io](https://dylanasdale.github.io)