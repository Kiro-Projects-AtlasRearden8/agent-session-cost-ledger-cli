"""Aggregate parsed log entries by day and format reports."""

from datetime import datetime
from typing import Any

from .parser import parse_timestamp


def normalize_timestamp(ts) -> datetime:
    """Normalize timestamp to datetime object."""
    if isinstance(ts, datetime):
        return ts
    return parse_timestamp(ts)


def aggregate_by_day(entries: list[dict]) -> dict[str, dict]:
    """Aggregate entries by day."""
    daily_data: dict[str, dict] = {}
    
    for entry in entries:
        ts = normalize_timestamp(entry["timestamp"])
        date_str = ts.strftime("%Y-%m-%d")
        if date_str not in daily_data:
            daily_data[date_str] = {
                "requests": 0,
                "tokens": 0,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "count": 0,
            }
        daily_data[date_str]["requests"] += entry.get("requests", 1)
        daily_data[date_str]["tokens"] += entry.get("tokens", 0)
        daily_data[date_str]["prompt_tokens"] += entry.get("prompt_tokens", 0)
        daily_data[date_str]["completion_tokens"] += entry.get("completion_tokens", 0)
        daily_data[date_str]["count"] += 1
    
    return daily_data


def calculate_remaining(daily: dict, tool: str, quota_config: dict) -> dict:
    """Calculate remaining quota for a day."""
    result = daily.copy()
    
    tool_config = quota_config.get(tool, {})
    requests_limit = tool_config.get("requests_per_day")
    tokens_limit = tool_config.get("tokens_per_day")
    
    if requests_limit is not None:
        result["requests_remaining"] = requests_limit - result["requests"]
        result["requests_pct"] = (result["requests"] / requests_limit * 100) if requests_limit > 0 else 100
    else:
        result["requests_remaining"] = None
        result["requests_pct"] = None
    
    if tokens_limit is not None:
        tokens = result.get("tokens")
        if tokens is not None:
            result["tokens_remaining"] = tokens_limit - tokens
            result["tokens_pct"] = (tokens / tokens_limit * 100) if tokens_limit > 0 else 100
        else:
            result["tokens_remaining"] = None
            result["tokens_pct"] = None
    else:
        result["tokens_remaining"] = None
        result["tokens_pct"] = None
    
    return result


def get_status_pct(pct: float | None) -> str:
    """Get status emoji based on percentage."""
    if pct is None:
        return "–"
    if pct >= 90:
        return "🔴"
    if pct >= 70:
        return "🟠"
    if pct >= 50:
        return "🟡"
    return "🟢"


def get_status_word(pct: float | None) -> str:
    """Get status word based on percentage."""
    if pct is None:
        return "N/A"
    if pct >= 90:
        return "CRITICAL"
    if pct >= 70:
        return "WARNING"
    if pct >= 50:
        return "OK"
    return "LOW"


def format_daily_report(daily_data: dict, tool: str, quota_config: dict) -> dict[str, Any]:
    """Format daily data into a report."""
    # Calculate remaining quota for each day
    calculated = {}
    for date_str, data in daily_data.items():
        calculated[date_str] = calculate_remaining(data, tool, quota_config)
    
    # Sort by date
    sorted_dates = sorted(calculated.keys())
    
    # Build table rows
    rows = []
    header = ["Date", "Requests", "Tokens", "Req. Used", "Tok. Used", "Status"]
    rows.append(header)
    
    global_status = "LOW"
    
    for date_str in sorted_dates:
        data = calculated[date_str]
        req_str = str(data["requests"])
        tok_str = str(data.get("tokens", "N/A"))
        req_pct = get_status_pct(data.get("requests_pct"))
        tok_pct = get_status_pct(data.get("tokens_pct"))
        req_word = get_status_word(data.get("requests_pct"))
        tok_word = get_status_word(data.get("tokens_pct"))
        status = f"Req:{req_pct}{req_word} Tok:{tok_pct}{tok_word}"
        
        # Track worst status
        requests_pct = data.get("requests_pct")
        tokens_pct = data.get("tokens_pct")
        if (requests_pct is not None and requests_pct >= 90) or (tokens_pct is not None and tokens_pct >= 90):
            global_status = "critical"
        elif (requests_pct is not None and requests_pct >= 70) or (tokens_pct is not None and tokens_pct >= 70):
            if global_status != "critical":
                global_status = "warning"
        
        req_pct_str = f"{data.get('requests_pct', 'N/A'):.1f}%" if data.get('requests_pct') is not None else "N/A"
        tok_pct_str = f"{data.get('tokens_pct', 'N/A'):.1f}%" if data.get('tokens_pct') is not None else "N/A"
        rows.append([date_str, req_str, tok_str, req_pct_str, tok_pct_str, status])
    
    # Calculate totals
    total_requests = sum(d["requests"] for d in daily_data.values())
    total_tokens = sum(d.get("tokens", 0) for d in daily_data.values())
    total_count = len(daily_data)
    
    # Build output structures
    table_lines = []
    
    # Header
    table_lines.append(f"Agent Session Cost Ledger - {tool}")
    table_lines.append("=" * 80)
    table_lines.append("")
    
    # Summary
    table_lines.append("Summary")
    table_lines.append("-" * 40)
    table_lines.append(f"Total days:      {total_count}")
    table_lines.append(f"Total requests:  {total_requests}")
    table_lines.append(f"Total tokens:    {total_tokens}")
    table_lines.append("")
    
    # Daily table
    table_lines.append("Daily Usage")
    table_lines.append("-" * 80)
    
    # Column widths
    widths = [10, 12, 12, 10, 10, 20]
    
    # Header row
    table_lines.append(f"{header[0]:<{widths[0]}} {header[1]:>{widths[1]}} {header[2]:>{widths[2]}} "
                       f"{header[3]:>{widths[3]}} {header[4]:>{widths[4]}} {header[5]:<{widths[5]}}")
    table_lines.append("-" * sum(widths))
    
    # Data rows
    for date_str in sorted_dates:
        data = calculated[date_str]
        req_str = str(data["requests"])
        tok_str = str(data.get("tokens", "N/A"))
        req_pct_str = f"{data.get('requests_pct', 'N/A'):.1f}%" if data.get('requests_pct') is not None else "N/A"
        tok_pct_str = f"{data.get('tokens_pct', 'N/A'):.1f}%" if data.get('tokens_pct') is not None else "N/A"
        req_pct = get_status_pct(data.get("requests_pct"))
        tok_pct = get_status_pct(data.get("tokens_pct"))
        req_word = get_status_word(data.get("requests_pct"))
        tok_word = get_status_word(data.get("tokens_pct"))
        status = f"Req:{req_pct}{req_word} Tok:{tok_pct}{tok_word}"
        
        table_lines.append(f"{date_str:<{widths[0]}} {req_str:>{widths[1]}} {tok_str:>{widths[2]}} "
                          f"{req_pct_str:>{widths[3]}} {tok_pct_str:>{widths[4]}} {status:<{widths[5]}}")
    
    table_lines.append("-" * sum(widths))
    table_lines.append("")
    
    # Quota info
    tool_config = quota_config.get(tool, {})
    if tool_config:
        table_lines.append("Quota Limits")
        table_lines.append("-" * 40)
        if tool_config.get("requests_per_day"):
            table_lines.append(f"Requests/day: {tool_config['requests_per_day']}")
        if tool_config.get("tokens_per_day"):
            table_lines.append(f"Tokens/day:   {tool_config['tokens_per_day']}")
        table_lines.append("")
    
    table = "\n".join(table_lines)
    
    # Build daily list for JSON
    daily_list = []
    for date_str in sorted_dates:
        data = calculated[date_str]
        day_entry = {
            "date": date_str,
            "requests": data["requests"],
        }
        if "tokens" in data:
            day_entry["tokens"] = data["tokens"]
        if "requests_remaining" in data:
            day_entry["requests_remaining"] = data["requests_remaining"]
        if "tokens_remaining" in data:
            day_entry["tokens_remaining"] = data["tokens_remaining"]
        daily_list.append(day_entry)
    
    return {
        "tool": tool,
        "generated_at": datetime.now().isoformat(),
        "total_days": total_count,
        "total_requests": total_requests,
        "total_tokens": total_tokens,
        "daily": daily_list,
        "table": table,
        "status": global_status,
    }