import unittest

from ablate import sections

PROMPT = """You classify tickets.

## Labels
positive, negative

## Format
Reply with JSON.
"""


class SectionsTest(unittest.TestCase):
    def test_parse_names_in_order(self):
        names = [s.name for s in sections.parse(PROMPT)]
        self.assertEqual(names, ["preamble", "Labels", "Format"])

    def test_no_preamble_when_prompt_starts_with_heading(self):
        names = [s.name for s in sections.parse("## A\nx\n## B\ny\n")]
        self.assertEqual(names, ["A", "B"])

    def test_render_round_trips(self):
        self.assertEqual(sections.render(sections.parse(PROMPT)), PROMPT)

    def test_without_drops_only_that_section(self):
        rest = sections.without(sections.parse(PROMPT), "Labels")
        self.assertNotIn("positive", sections.render(rest))
        self.assertIn("Reply with JSON.", sections.render(rest))

    def test_without_unknown_section_names_the_known_ones(self):
        with self.assertRaisesRegex(KeyError, "Labels, Format"):
            sections.without(sections.parse(PROMPT), "Nope")

    def test_duplicate_names_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate section names: A"):
            sections.parse("## A\nx\n## A\ny\n")


if __name__ == "__main__":
    unittest.main()
