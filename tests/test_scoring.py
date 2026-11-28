import unittest

from ablate.scoring import Score, parse_label, score


class ScoringTest(unittest.TestCase):
    def test_correct_label(self):
        self.assertEqual(score('{"label": "positive"}', "positive"), Score(True, True))

    def test_wrong_label_is_valid_but_incorrect(self):
        self.assertEqual(score('{"label": "negative"}', "positive"), Score(True, False))

    def test_prose_is_invalid(self):
        self.assertEqual(score("The ticket looks happy.", "positive"), Score(False, False))

    def test_wrong_shapes_are_invalid(self):
        for reply in ('["positive"]', '{"label": 3}', '{"other": "x"}', "null", ""):
            self.assertIsNone(parse_label(reply), reply)


if __name__ == "__main__":
    unittest.main()
