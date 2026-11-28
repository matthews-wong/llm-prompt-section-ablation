"""Run a golden set against a prompt and against each one-section-removed variant."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ablate import sections
from ablate.provider import Provider
from ablate.scoring import score


@dataclass(frozen=True)
class Case:
    id: str
    ticket: str
    label: str


@dataclass(frozen=True)
class Result:
    accuracy: float
    valid_rate: float
    size: int


@dataclass(frozen=True)
class Ablation:
    section: str
    tokens_saved: int
    result: Result

    def accuracy_drop(self, baseline: Result) -> float:
        return baseline.accuracy - self.result.accuracy

    def valid_drop(self, baseline: Result) -> float:
        return baseline.valid_rate - self.result.valid_rate


def load_cases(path: Path) -> list[Case]:
    cases = []
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            cases.append(Case(row["id"], row["ticket"], row["label"]))
        except (json.JSONDecodeError, KeyError) as err:
            raise ValueError(f"{path}:{number}: bad case ({err!r})") from err
    if not cases:
        raise ValueError(f"{path}: no cases")
    return cases


def evaluate(prompt: str, cases: list[Case], provider: Provider) -> Result:
    scores = [score(provider.complete(prompt, c.ticket), c.label) for c in cases]
    return Result(
        accuracy=sum(s.correct for s in scores) / len(scores),
        valid_rate=sum(s.valid_json for s in scores) / len(scores),
        size=len(scores),
    )


def estimate_tokens(text: str) -> int:
    """Whitespace-word count: crude, but stable and good enough to rank sections."""
    return len(text.split())


def ablate(
    prompt: str, cases: list[Case], provider: Provider, keep: frozenset[str] = frozenset()
) -> tuple[Result, list[Ablation]]:
    parsed = sections.parse(prompt)
    full_tokens = estimate_tokens(sections.render(parsed))
    baseline = evaluate(sections.render(parsed), cases, provider)
    rows = []
    for section in parsed:
        if section.name in keep:
            continue
        variant = sections.render(sections.without(parsed, section.name))
        rows.append(
            Ablation(
                section.name,
                full_tokens - estimate_tokens(variant),
                evaluate(variant, cases, provider),
            )
        )
    return baseline, rows
