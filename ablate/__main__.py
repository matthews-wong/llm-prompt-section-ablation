"""CLI: python3 -m ablate PROMPT CASES [--keep NAME ...]"""

from __future__ import annotations

import argparse
from pathlib import Path

from ablate.provider import FakeProvider
from ablate.runner import Result, ablate, load_cases


def format_table(baseline: Result, rows: list, name: str) -> str:
    lines = [
        f"{name}: baseline accuracy {baseline.accuracy:.0%}, "
        f"valid JSON {baseline.valid_rate:.0%} on {baseline.size} cases",
        f"{'section':<12}{'tokens saved':>13}{'accuracy drop':>15}{'valid drop':>12}",
    ]
    for row in sorted(rows, key=lambda r: r.accuracy_drop(baseline), reverse=True):
        lines.append(
            f"{row.section:<12}{row.tokens_saved:>13}"
            f"{row.accuracy_drop(baseline):>+15.0%}{row.valid_drop(baseline):>+12.0%}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ablate", description=__doc__)
    parser.add_argument("prompt", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--keep", nargs="*", default=[], help="sections never removed")
    args = parser.parse_args(argv)
    baseline, rows = ablate(
        args.prompt.read_text(), load_cases(args.cases), FakeProvider(), frozenset(args.keep)
    )
    print(format_table(baseline, rows, args.prompt.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
