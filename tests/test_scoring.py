import unittest

from chain_reaction_express.cards import STARTER_CARDS
from chain_reaction_express.rounds import get_round_info
from chain_reaction_express.scoring import resolve_lineup


class StarterScoringTests(unittest.TestCase):
    def test_catalyst_does_not_boost_a_card_to_its_left(self):
        score, steps = resolve_lineup(STARTER_CARDS)

        self.assertEqual(score, 3)
        self.assertEqual(get_round_info(1)["target"], 5)
        self.assertLess(score, get_round_info(1)["target"])
        self.assertEqual(
            steps,
            [
                ("Exotherm", 3, ""),
                ("Catalyst", 0, ""),
            ],
        )

    def test_catalyst_boosts_a_card_to_its_right(self):
        lineup = list(reversed(STARTER_CARDS))
        score, steps = resolve_lineup(lineup)

        self.assertEqual(score, 6)
        self.assertEqual(
            steps,
            [
                ("Catalyst", 0, ""),
                ("Exotherm", 6, "Catalyst -> Exotherm"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
