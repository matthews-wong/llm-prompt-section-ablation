import unittest
from pathlib import Path

from ablate.__main__ import format_table
from ablate.provider import FakeProvider
from ablate.runner import ablate, load_cases

ROOT = Path(__file__).resolve().parent.parent / "fixtures"


class FixtureAblationTest(unittest.TestCase):
    def setUp(self):
        prompt = (ROOT / "prompt.md").read_text()
        self.cases = load_cases(ROOT / "cases.jsonl")
        self.baseline, self.rows = ablate(prompt, self.cases, FakeProvider())
        self.drops = {r.section: r.accuracy_drop(self.baseline) for r in self.rows}

    def test_fixture_size(self):
        self.assertEqual(self.baseline.size, 10)

    def test_full_prompt_is_perfect(self):
        self.assertEqual((self.baseline.accuracy, self.baseline.valid_rate), (1.0, 1.0))

    def test_load_bearing_sections_are_found(self):
        self.assertAlmostEqual(self.drops["Format"], 1.0)
        self.assertAlmostEqual(self.drops["Labels"], 1.0)
        self.assertAlmostEqual(self.drops["Examples"], 0.3)

    def test_dead_weight_sections_are_found(self):
        self.assertEqual(self.drops["Tone"], 0.0)
        self.assertEqual(self.drops["preamble"], 0.0)

    def test_table_lists_most_damaging_section_first(self):
        table = format_table(self.baseline, self.rows, "prompt.md").splitlines()
        self.assertTrue(table[2].startswith(("Labels", "Format")))
        self.assertIn("on 10 cases", table[0])


if __name__ == "__main__":
    unittest.main()
