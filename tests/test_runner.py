import tempfile
import unittest
from pathlib import Path

from ablate.runner import Case, ablate, evaluate, load_cases


class StubProvider:
    """Answers positive whenever the prompt still contains the word KEY."""

    def complete(self, prompt: str, ticket: str) -> str:
        return '{"label": "positive"}' if "KEY" in prompt else "nope"


PROMPT = "intro\n\n## Core\nKEY\n\n## Filler\nblah blah blah\n"
CASES = [Case("a", "x", "positive"), Case("b", "y", "positive")]


class RunnerTest(unittest.TestCase):
    def test_evaluate_counts_accuracy_and_validity(self):
        cases = [Case("a", "x", "positive"), Case("b", "y", "negative")]
        result = evaluate(PROMPT, cases, StubProvider())
        self.assertEqual((result.accuracy, result.valid_rate, result.size), (0.5, 1.0, 2))

    def test_ablating_core_hurts_and_filler_does_not(self):
        baseline, rows = ablate(PROMPT, CASES, StubProvider())
        drops = {r.section: r.accuracy_drop(baseline) for r in rows}
        self.assertEqual(drops, {"preamble": 0.0, "Core": 1.0, "Filler": 0.0})

    def test_tokens_saved_for_filler(self):
        _, rows = ablate(PROMPT, CASES, StubProvider())
        filler = next(r for r in rows if r.section == "Filler")
        self.assertEqual(filler.tokens_saved, 5)  # "##", "Filler" and three words

    def test_keep_skips_protected_sections(self):
        _, rows = ablate(PROMPT, CASES, StubProvider(), keep=frozenset({"Core"}))
        self.assertNotIn("Core", [r.section for r in rows])

    def test_load_cases_reports_line_of_bad_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.jsonl"
            path.write_text('{"id": "a", "ticket": "t", "label": "l"}\n{"id": "b"}\n')
            with self.assertRaisesRegex(ValueError, r"c\.jsonl:2"):
                load_cases(path)


if __name__ == "__main__":
    unittest.main()
