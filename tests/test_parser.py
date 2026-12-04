"""Tests for log file parsers."""

import json
import pytest
from pathlib import Path

from agent_session_cost_ledger_cli.parser import (
    parse_log_file,
    detect_tool_type,
    parse_github_copilot_entry,
    parse_continue_entry,
    parse_sourcegraph_cody_entry,
)


class TestDetectToolType:
    """Tests for detect_tool_type function."""

    def test_github_copilot_detection(self):
        """Detect GitHub Copilot logs."""
        data = {
            "requestId": "req_abc",
            "request": {"prompt": "test"},
            "response": {"completion": "test"},
        }
        assert detect_tool_type(data) == "github_copilot_free"

    def test_continue_detection(self):
        """Detect Continue logs."""
        data = {
            "sessionId": "sess_123",
            "model": "claude-3-5-sonnet",
            "messages": [],
        }
        assert detect_tool_type(data) == "continue_free"

    def test_cody_detection(self):
        """Detect Sourcegraph Cody logs."""
        data = {
            "requestId": "cody_req_123",
            "metadata": {"source": "cody-chat"},
        }
        assert detect_tool_type(data) == "sourcegraph_cody_free"

    def test_unknown_detection(self):
        """Detect unknown tool types."""
        data = {"random": "data"}
        assert detect_tool_type(data) == "unknown"


class TestParseLogFile:
    """Tests for parse_log_file function."""

    def test_parse_github_copilot_file(self, tmp_path):
        """Parse GitHub Copilot sample file."""
        fixture = tmp_path / "copilot.json"
        fixture.write_text(
            json.dumps(
                {
                    "entries": [
                        {
                            "timestamp": "2026-01-15T10:00:00",
                            "request": {
                                "timestamp": "2026-01-15T10:00:00",
                                "metadata": {"prompt_tokens": 100, "completion_tokens": 50},
                            },
                            "response": {
                                "metadata": {"completion_tokens": 50, "total_tokens": 150}
                            },
                        }
                    ]
                }
            )
        )
        entries, tool = parse_log_file(fixture)
        assert tool == "github_copilot_free"
        assert len(entries) == 1
        assert entries[0]["requests"] == 1
        assert entries[0]["tokens"] == 150

    def test_parse_continue_file(self, tmp_path):
        """Parse Continue sample file."""
        fixture = tmp_path / "continue.json"
        fixture.write_text(
            json.dumps(
                [
                    {
                        "timestamp": "2026-01-15T10:00:00",
                        "sessionId": "sess_1",
                        "messages": [
                            {"role": "user", "content": "Hello"},
                            {"role": "assistant", "content": "Hi there!"},
                        ],
                    }
                ]
            )
        )
        entries, tool = parse_log_file(fixture)
        assert tool == "continue_free"
        assert len(entries) == 1
        assert entries[0]["requests"] >= 1

    def test_parse_cody_file(self, tmp_path):
        """Parse Cody sample file."""
        fixture = tmp_path / "cody.json"
        fixture.write_text(
            json.dumps(
                [
                    {
                        "timestamp": "2026-01-15T10:00:00",
                        "requestId": "req_1",
                        "metadata": {"source": "cody-chat"},
                        "response": {"tokens": 300},
                    }
                ]
            )
        )
        entries, tool = parse_log_file(fixture)
        assert tool == "sourcegraph_cody_free"
        assert len(entries) == 1
        assert entries[0]["requests"] == 1
        assert entries[0]["tokens"] == 300


class TestParseEntries:
    """Tests for individual entry parsers."""

    def test_parse_github_copilot_entry_basic(self):
        """Parse basic GitHub Copilot entry."""
        entry = {
            "timestamp": "2026-01-15T10:00:00",
            "request": {
                "timestamp": "2026-01-15T10:00:00",
                "metadata": {"prompt_tokens": 100, "completion_tokens": 50},
            },
            "response": {"metadata": {"completion_tokens": 50, "total_tokens": 150}},
        }
        result = parse_github_copilot_entry(entry)
        assert result is not None
        assert result["requests"] == 1
        assert result["tokens"] == 150

    def test_parse_github_copilot_entry_missing_fields(self):
        """Handle GitHub Copilot entry with missing fields."""
        entry = {"timestamp": "2026-01-15T10:00:00"}
        result = parse_github_copilot_entry(entry)
        assert result is None

    def test_parse_continue_entry_basic(self):
        """Parse basic Continue entry."""
        entry = {
            "timestamp": "2026-01-15T10:00:00",
            "sessionId": "sess_1",
            "messages": [
                {"role": "user", "content": "Hello world"},
            ],
        }
        result = parse_continue_entry(entry)
        assert result is not None
        assert result["requests"] >= 1
        assert result["tokens"] > 0

    def test_parse_cody_entry_basic(self):
        """Parse basic Cody entry."""
        entry = {
            "timestamp": "2026-01-15T10:00:00",
            "requestId": "req_1",
            "response": {"tokens": 250},
        }
        result = parse_sourcegraph_cody_entry(entry)
        assert result is not None
        assert result["requests"] == 1
        assert result["tokens"] == 250