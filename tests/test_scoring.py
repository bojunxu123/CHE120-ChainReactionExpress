import unittest

from chain_reaction_express.cards import STARTER_CARDS
from chain_reaction_express.rounds import get_round_info
from chain_reaction_express.scoring import resolve_lineup


class StarterScoringTests(unittest.TestCase):
    def test_starter_lineup_scores_seven_and_clears_round_one_target(self):
        score, steps = resolve_lineup(STARTER_CARDS)

        self.assertEqual(score, 7)
        self.assertEqual(get_round_info(1)["target"], 5)
        self.assertGreaterEqual(score, get_round_info(1)["target"])
        self.assertEqual(
            steps,
            [
                ("Exotherm", 3, ""),
                ("Catalyst", 4, "Exotherm -> Catalyst"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
