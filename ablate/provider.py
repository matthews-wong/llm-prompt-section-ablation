"""Provider seam: everything that talks to a model goes through `complete`."""

from __future__ import annotations

import json
import re
from typing import Protocol

NEGATIONS = ("not", "never", "no longer")
POSITIVE_WORDS = ("great", "love", "fast", "helpful")
# "bad" is the one word whose polarity flips under negation ("not bad").
AMBIGUOUS_WORD = "bad"
NEGATIVE_WORDS = ("broken", "slow", "refund", "crash", "rude")
# Without a label list the fake answers in its own vocabulary.
FREE_FORM = {"positive": "happy", "negative": "angry", "neutral": "fine"}
LABEL_LINE = re.compile(r"^labels?\s*:?\s*(?P<labels>.+)$", re.IGNORECASE | re.MULTILINE)


class Provider(Protocol):
    def complete(self, prompt: str, ticket: str) -> str: ...


class FakeProvider:
    """Deterministic stand-in that reacts to what the prompt contains.

    It behaves like a small model whose quality depends on the prompt:
    a label list pins the vocabulary, worked examples teach negation, and a
    JSON instruction switches the output format.
    """

    def complete(self, prompt: str, ticket: str) -> str:
        label = self._classify(ticket, handles_negation="Example" in prompt)
        if "labels" in prompt.lower():
            allowed = self._allowed_labels(prompt)
            shown = label if label in allowed else allowed[0]
        else:
            shown = FREE_FORM[label]
        if "json" in prompt.lower():
            return json.dumps({"label": shown})
        return f"The ticket looks {shown}."

    @staticmethod
    def _classify(ticket: str, handles_negation: bool) -> str:
        words = ticket.lower()
        score = sum(w in words for w in POSITIVE_WORDS)
        score -= sum(w in words for w in NEGATIVE_WORDS)
        if AMBIGUOUS_WORD in words:
            negated = handles_negation and _negated(words, AMBIGUOUS_WORD)
            score += 1 if negated else -1
        if score > 0:
            return "positive"
        return "negative" if score < 0 else "neutral"

    @staticmethod
    def _allowed_labels(prompt: str) -> list[str]:
        match = LABEL_LINE.search(prompt)
        if not match:
            return ["neutral"]
        return [x.strip() for x in match["labels"].split(",") if x.strip()]


def _negated(words: str, target: str) -> bool:
    before = words.split(target)[0].split()[-2:]
    return any(n in " ".join(before) for n in NEGATIONS)
