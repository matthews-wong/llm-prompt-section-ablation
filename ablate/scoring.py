"""Score one model reply. Replies are untrusted: parsed, never executed."""

from __future__ import annotations

import json
from dataclasses import dataclass

LABEL_KEY = "label"


@dataclass(frozen=True)
class Score:
    valid_json: bool
    correct: bool


def parse_label(reply: str) -> str | None:
    """The label from a `{"label": "<str>"}` reply, or None if it is not one."""
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or not isinstance(data.get(LABEL_KEY), str):
        return None
    return data[LABEL_KEY]


def score(reply: str, expected: str) -> Score:
    label = parse_label(reply)
    return Score(valid_json=label is not None, correct=label == expected)
