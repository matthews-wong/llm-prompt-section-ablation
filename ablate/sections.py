"""Split a prompt into named sections and rebuild it without one of them."""

from __future__ import annotations

import re
from dataclasses import dataclass

HEADING = re.compile(r"^## +(?P<name>\S.*?)\s*$")
PREAMBLE = "preamble"


@dataclass(frozen=True)
class Section:
    name: str
    body: str

    def render(self) -> str:
        if self.name == PREAMBLE:
            return self.body
        return f"## {self.name}\n{self.body}"


def parse(prompt: str) -> list[Section]:
    """Sections in order; text before the first heading is the preamble."""
    sections: list[Section] = []
    name = PREAMBLE
    lines: list[str] = []

    def flush() -> None:
        body = "\n".join(lines).strip("\n")
        if name != PREAMBLE or body:
            sections.append(Section(name, body))

    for line in prompt.splitlines():
        match = HEADING.match(line)
        if match:
            flush()
            name, lines = match["name"], []
        else:
            lines.append(line)
    flush()

    names = [s.name for s in sections]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        raise ValueError(f"duplicate section names: {', '.join(duplicates)}")
    return sections


def render(sections: list[Section]) -> str:
    return "\n\n".join(s.render() for s in sections) + "\n"


def without(sections: list[Section], name: str) -> list[Section]:
    if name not in {s.name for s in sections}:
        known = ", ".join(s.name for s in sections)
        raise KeyError(f"no section named {name!r}; known sections: {known}")
    return [s for s in sections if s.name != name]
