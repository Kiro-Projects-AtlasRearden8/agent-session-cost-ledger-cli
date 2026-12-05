"""Log file parsers for different AI coding tools."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def parse_timestamp(ts_str: str) -> datetime:
    """Parse various timestamp formats."""
    formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%fZ",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(ts_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Cannot parse timestamp: {ts_str}")


def detect_tool_type(data: dict | list) -> str:
    """Detect the AI coding tool from log structure."""
    # If it's a list, check the first item
    if isinstance(data, list):
        if len(data) == 0:
            return "unknown"
        data = data[0]
    
    # Check for entries dict wrapper (GitHub Copilot style)
    if isinstance(data, dict) and "entries" in data:
        entries = data["entries"]
        if isinstance(entries, list) and len(entries) > 0:
            data = entries[0]
    
    # Sourcegraph Cody Free (check first - more specific condition)
    if "requestId" in data and "metadata" in data and "source" in data.get("metadata", {}):
        if data["metadata"]["source"] == "cody-chat":
            return "sourcegraph_cody_free"
    # GitHub Copilot Free
    if "requestId" in data and "request" in data:
        return "github_copilot_free"
    # Continue (free tier)
    if "sessionId" in data and "model" in data:
        return "continue_free"
    return "unknown"


def parse_github_copilot_entry(entry: dict) -> dict | None:
    """Parse a GitHub Copilot log entry."""
    try:
        if "request" not in entry or "response" not in entry:
            return None
        req = entry["request"]
        resp = entry["response"]
        
        timestamp = parse_timestamp(req.get("timestamp", entry.get("timestamp", "")))
        
        # Copilot logs token usage in various formats
        prompt_tokens = req.get("prompt_tokens", 0)
        completion_tokens = resp.get("completion_tokens", 0)
        total_tokens = prompt_tokens + completion_tokens
        
        # Try to find token info in metadata
        if "metadata" in req:
            meta = req["metadata"]
            if "prompt_tokens" in meta:
                prompt_tokens = meta["prompt_tokens"]
            if "completion_tokens" in meta:
                completion_tokens = meta["completion_tokens"]
            if "total_tokens" in meta:
                total_tokens = meta["total_tokens"]
        
        return {
            "timestamp": timestamp,
            "requests": 1,
            "tokens": total_tokens,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        }
    except (KeyError, ValueError):
        return None


def parse_continue_entry(entry: dict) -> dict | None:
    """Parse a Continue log entry."""
    try:
        if "messages" not in entry:
            return None
        
        timestamp_str = entry.get("timestamp", entry.get("time", ""))
        timestamp = parse_timestamp(timestamp_str)
        
        # Count messages as approximate request proxy
        messages = entry["messages"]
        # Each turn in chat counts as a request
        request_count = sum(1 for m in messages if m.get("role") == "user")
        
        # Try to find token usage
        tokens = 0
        for msg in messages:
            content = msg.get("content", "")
            if isinstance(content, str):
                # Approximate token count (4 chars ≈ 1 token)
                tokens += len(content) // 4
        
        return {
            "timestamp": timestamp,
            "requests": max(1, request_count),
            "tokens": tokens,
        }
    except (KeyError, ValueError):
        return None


def parse_sourcegraph_cody_entry(entry: dict) -> dict | None:
    """Parse a Sourcegraph Cody log entry."""
    try:
        timestamp_str = entry.get("timestamp", entry.get("time", ""))
        timestamp = parse_timestamp(timestamp_str)
        
        # Cody logs tokens in response
        tokens = 0
        if "response" in entry:
            resp = entry["response"]
            if "tokens" in resp:
                tokens = resp["tokens"]
            elif "usage" in resp:
                tokens = resp["usage"].get("total_tokens", 0)
        
        return {
            "timestamp": timestamp,
            "requests": 1,
            "tokens": tokens,
        }
    except (KeyError, ValueError):
        return None


def parse_log_file(file_path: Path) -> tuple[list[dict], str | None]:
    """Parse a JSON log file and return entries with detected tool type."""
    with open(file_path) as f:
        data = json.load(f)
    
    # Detect tool type from data structure
    tool = detect_tool_type(data)
    
    entries = []
    
    # Handle different log formats
    if tool == "github_copilot_free":
        if isinstance(data, list):
            for entry in data:
                parsed = parse_github_copilot_entry(entry)
                if parsed:
                    entries.append(parsed)
        elif isinstance(data, dict) and "entries" in data:
            for entry in data["entries"]:
                parsed = parse_github_copilot_entry(entry)
                if parsed:
                    entries.append(parsed)
        else:
            parsed = parse_github_copilot_entry(data)
            if parsed:
                entries.append(parsed)
    
    elif tool == "continue_free":
        if isinstance(data, list):
            for entry in data:
                parsed = parse_continue_entry(entry)
                if parsed:
                    entries.append(parsed)
        else:
            parsed = parse_continue_entry(data)
            if parsed:
                entries.append(parsed)
    
    elif tool == "sourcegraph_cody_free":
        if isinstance(data, list):
            for entry in data:
                parsed = parse_sourcegraph_cody_entry(entry)
                if parsed:
                    entries.append(parsed)
        elif isinstance(data, dict) and "entries" in data:
            for entry in data["entries"]:
                parsed = parse_sourcegraph_cody_entry(entry)
                if parsed:
                    entries.append(parsed)
        else:
            parsed = parse_sourcegraph_cody_entry(data)
            if parsed:
                entries.append(parsed)
    
    return entries, tool