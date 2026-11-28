import json
import unittest

from ablate.provider import FakeProvider

FULL = """Classify the ticket.

## Labels
Labels: positive, negative, neutral

## Format
Reply as JSON.

## Examples
Example: not bad -> positive
"""
provider = FakeProvider()


class FakeProviderTest(unittest.TestCase):
    def test_full_prompt_returns_json_label(self):
        out = json.loads(provider.complete(FULL, "broken and slow"))
        self.assertEqual(out, {"label": "negative"})

    def test_examples_teach_negation(self):
        out = json.loads(provider.complete(FULL, "not bad at all"))
        self.assertEqual(out["label"], "positive")

    def test_without_examples_negation_is_missed(self):
        prompt = FULL.split("## Examples")[0]
        out = json.loads(provider.complete(prompt, "not bad at all"))
        self.assertEqual(out["label"], "negative")

    def test_without_format_answer_is_prose(self):
        prompt = FULL.replace("Reply as JSON.", "Reply briefly.")
        self.assertTrue(provider.complete(prompt, "great").startswith("The ticket"))

    def test_without_labels_vocabulary_is_free_form(self):
        out = provider.complete("Classify the ticket.", "broken")
        self.assertIn("angry", out)

    def test_deterministic(self):
        self.assertEqual(provider.complete(FULL, "slow"), provider.complete(FULL, "slow"))


if __name__ == "__main__":
    unittest.main()
