Problem: Solo builders using free-tier AI coding CLIs (like GitHub Copilot Free, Continue, or Sourcegraph Cody) have no visibility into their daily API usage—when they'll hit quota limits, how many requests/tokens they've used, or how much budget remains—because these tools don't show usage dashboards, leading to unexpected service interruptions mid-workflow. Example: A solo developer hits 50 free requests/day from GitHub Copilot at 3 PM without realizing, wasting hours waiting until the next day.

Who: Solo builders, indie hackers, and early-stage developers who rely on free-tier AI coding tools and work in focused bursts, often hitting limits without warning.

Today: They manually check each tool's website or web UI for usage stats, or guess based on session length—both are error-prone, disruptive (switching contexts), and impossible to track across multiple tools in one place.

Alternatives: 
1. `token-count-cli` by OpenRouter—counts tokens in text but doesn't read usage logs or track daily limits.
2. `copilot-cli`—commands GitHub Copilot but only for auth/status, no usage history or quota tracking.

Why this wins: Reads JSON export logs from multiple free AI CLIs, parses request/tokens, aggregates by day, shows remaining quota with visual indicators, and runs as a simple CLI—no browser context switching, portable, local-first.

VERDICT: BUILD