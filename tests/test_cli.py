"""Tests for CLI entry point."""

import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime


def test_cli_help():
    """Test CLI help output."""
    result = subprocess.run(
        [sys.executable, "-m", "agent_session_cost_ledger_cli.cli", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Track AI coding tool usage" in result.stdout
    assert "usage:" in result.stdout.lower()


def test_cli_with_github_copilot_fixture():
    """Test CLI with GitHub Copilot fixture."""
    fixture_path = Path(__file__).parent / "fixtures" / "github_copilot_sample.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            str(fixture_path),
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode == 0
    assert "2026-01-15" in result.stdout
    assert "Total requests:" in result.stdout


def test_cli_with_continue_fixture():
    """Test CLI with Continue fixture."""
    fixture_path = Path(__file__).parent / "fixtures" / "continue_sample.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            str(fixture_path),
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode == 0
    assert "2026-01-15" in result.stdout


def test_cli_with_cody_fixture():
    """Test CLI with Cody fixture."""
    fixture_path = Path(__file__).parent / "fixtures" / "cody_sample.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            str(fixture_path),
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode == 0
    assert "2026-01-15" in result.stdout
    assert "cody-chat" in result.stdout or "sourcegraph_cody_free" in result.stdout


def test_cli_json_output():
    """Test CLI JSON output format."""
    fixture_path = Path(__file__).parent / "fixtures" / "github_copilot_sample.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            "--format",
            "json",
            str(fixture_path),
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert "tool" in data
    assert "daily" in data
    assert isinstance(data["daily"], list)


def test_cli_csv_output():
    """Test CLI CSV output format."""
    fixture_path = Path(__file__).parent / "fixtures" / "github_copilot_sample.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            "--format",
            "csv",
            str(fixture_path),
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode == 0
    lines = result.stdout.strip().split("\n")
    assert lines[0] == "date,requests,tokens,requests_remaining,tokens_remaining"
    assert len(lines) >= 2  # Header + at least one data row


def test_cli_missing_file():
    """Test CLI with missing file."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "agent_session_cost_ledger_cli.cli",
            "/nonexistent/file.json",
        ],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent,
    )
    assert result.returncode != 0
    assert "Error" in result.stderr or "not found" in result.stderr.lower()


def test_cli_no_entries():
    """Test CLI with empty log."""
    import tempfile
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([], f)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "agent_session_cost_ledger_cli.cli",
                temp_path,
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
    finally:
        Path(temp_path).unlink()