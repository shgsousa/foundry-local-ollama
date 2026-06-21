"""Utility functions"""

import json
from typing import Any


def pretty_print_json(data: Any) -> None:
    """Pretty print JSON data"""
    print(json.dumps(data, indent=2))


def format_tokens(usage: dict[str, int]) -> str:
    """Format token usage for display"""
    return (
        f"Tokens - Prompt: {usage['prompt_tokens']}, "
        f"Completion: {usage['completion_tokens']}, "
        f"Total: {usage['total_tokens']}"
    )
