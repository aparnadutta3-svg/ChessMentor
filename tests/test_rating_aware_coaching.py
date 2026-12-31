import unittest

import chess

from core.coaching import calculate_target_rating
from core.game_coach import build_game_lessons


class RatingAwareCoachingTests(unittest.TestCase):
    def setUp(self):
        self.board = chess.Board()
        self.move_analysis = {
            "move_id": "M001",
            "ply_index": 1,
            "move_number": 1,
            "player": "White",
            "played_move": "a3",
            "centipawn_loss": 25,
            "win_probability_loss": 0.06,
            "mate_loss": None,
            "classification": "Mistake",
            "engine_best_move": "e4",
            "score_before": {"type": "cp", "value": 20},
            "score_after": {"type": "cp", "value": -5},
            "score_after_best": {"type": "cp", "value": 20},
            "brilliant_evidence": None,
            "fen": self.board.fen(),
            "candidate_moves": [
                {
                    "move": "e4",
                    "evaluation": 0.20,
                    "score": {"type": "cp", "value": 20},
                },
                {
                    "move": "Nf3",
                    "evaluation": -0.05,
                    "score": {"type": "cp", "value": -5},
                },
            ],
            "available_principal_variations": {},
            "should_explain": True,
            "selection_reasons": ["Move classified as Mistake"],
            "selection_priority": 100,
        }

    def test_target_is_rapid_plus_200(self):
        self.assertEqual(calculate_target_rating(1400), 1600)
        self.assertEqual(calculate_target_rating(1400, stage=2), 1800)

    def test_target_changes_coaching_choice_without_changing_engine_best(self):
        beginner_target = build_game_lessons(
            [self.move_analysis],
            1000,
            include_all_moves=True,
            allow_llm=False,
        )[0]
        advanced_target = build_game_lessons(
            [self.move_analysis],
            1600,
            include_all_moves=True,
            allow_llm=False,
        )[0]

        self.assertEqual(beginner_target["engine_best_move"], "e4")
        self.assertEqual(beginner_target["recommended_move"], "Nf3")
        self.assertEqual(beginner_target["engine_score"]["value"], 20)
        self.assertEqual(beginner_target["recommended_score"]["value"], -5)
        self.assertEqual(beginner_target["target_rating"], 1000)
        self.assertEqual(advanced_target["engine_best_move"], "e4")
        self.assertEqual(advanced_target["recommended_move"], "e4")
        self.assertEqual(advanced_target["target_rating"], 1600)
        self.assertIn("Plan:", beginner_target["explanation"])
        self.assertIn("Stockfish's strongest move is e4", beginner_target["explanation"])


if __name__ == "__main__":
    unittest.main()
