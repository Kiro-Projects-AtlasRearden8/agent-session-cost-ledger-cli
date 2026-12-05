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
    parse_timestamp,
)