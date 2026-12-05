"""Tests for aggregation and report formatting."""

import pytest
from datetime import datetime

from agent_session_cost_ledger_cli.aggregator import (
    aggregate_by_day,
    calculate_remaining,
    format_daily_report,
)


class TestAggregateByDay:
    """Tests for aggregate_by_day function."""

    def test_aggregate_single_day(self):
        """Aggregate entries for a single day."""
        entries = [
            {
                "timestamp": datetime(2026, 1, 15, 10, 0, 0),
                "requests": 1,
                "tokens": 150,
                "prompt_tokens": 100,
                "completion_tokens": 50,
            },
            {
                "timestamp": datetime(2026, 1, 15, 14, 0, 0),
                "requests": 1,
                "tokens": 200,
                "prompt_tokens": 120,
                "completion_tokens": 80,
            },
        ]
        result = aggregate_by_day(entries)
        assert len(result) == 1
        assert result["2026-01-15"]["requests"] == 2
        assert result["2026-01-15"]["tokens"] == 350

    def test_aggregate_multiple_days(self):
        """Aggregate entries across multiple days."""
        entries = [
            {
                "timestamp": datetime(2026, 1, 15, 10, 0, 0),
                "requests": 1,
                "tokens": 150,
            },
            {
                "timestamp": datetime(2026, 1, 16, 10, 0, 0),
                "requests": 1,
                "tokens": 250,
            },
        ]
        result = aggregate_by_day(entries)
        assert len(result) == 2
        assert "2026-01-15" in result
        assert "2026-01-16" in result
        assert result["2026-01-16"]["tokens"] == 250


class TestCalculateRemaining:
    """Tests for calculate_remaining function."""

    def test_calculate_with_requests_limit(self):
        """Calculate remaining requests."""
        daily = {"requests": 30, "tokens": 10000}
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = calculate_remaining(daily, tool, quota)
        assert result["requests_remaining"] == 20
        assert result["requests_pct"] == 60.0

    def test_calculate_with_tokens_limit(self):
        """Calculate remaining tokens."""
        daily = {"requests": 10, "tokens": 75000}
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = calculate_remaining(daily, tool, quota)
        assert result["tokens_remaining"] == 25000
        assert result["tokens_pct"] == 75.0

    def test_calculate_without_limits(self):
        """Handle missing quota limits."""
        daily = {"requests": 100, "tokens": 50000}
        tool = "github_copilot_free"
        quota = {"github_copilot_free": {}}  # No limits
        result = calculate_remaining(daily, tool, quota)
        assert result["requests_remaining"] is None
        assert result["tokens_remaining"] is None


class TestFormatDailyReport:
    """Tests for format_daily_report function."""

    def test_format_simple_report(self):
        """Format a simple daily report."""
        daily_data = {
            "2026-01-15": {
                "requests": 20,
                "tokens": 15000,
            },
            "2026-01-16": {
                "requests": 45,
                "tokens": 32000,
            },
        }
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = format_daily_report(daily_data, tool, quota)
        
        assert result["tool"] == tool
        assert len(result["daily"]) == 2
        assert "table" in result
        assert result["total_requests"] == 65
        
        # Check daily entries
        daily_list = result["daily"]
        assert daily_list[0]["date"] == "2026-01-15"
        assert daily_list[0]["requests_remaining"] == 30
        
        # Check status - 90% or more is critical
        assert result["status"] in ("warning", "critical")

    def test_format_critical_status(self):
        """Format report with critical status."""
        daily_data = {
            "2026-01-15": {
                "requests": 48,
                "tokens": 95000,
            },
        }
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = format_daily_report(daily_data, tool, quota)
        
        assert result["status"] == "critical"

    def test_format_warning_status(self):
        """Format report with warning status."""
        daily_data = {
            "2026-01-15": {
                "requests": 38,
                "tokens": 65000,
            },
        }
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = format_daily_report(daily_data, tool, quota)
        
        assert result["status"] == "warning"

    def test_format_table_output(self):
        """Verify table output format."""
        daily_data = {
            "2026-01-15": {
                "requests": 10,
                "tokens": 5000,
            },
        }
        tool = "github_copilot_free"
        quota = {
            "github_copilot_free": {"requests_per_day": 50, "tokens_per_day": 100000}
        }
        result = format_daily_report(daily_data, tool, quota)
        
        table = result["table"]
        assert "Agent Session Cost Ledger" in table
        assert "2026-01-15" in table
        assert "Quota Limits" in table
        assert "Requests/day: 50" in table