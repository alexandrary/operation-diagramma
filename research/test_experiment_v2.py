import unittest

from research import experiment_v2 as model


class ExperimentV2Tests(unittest.TestCase):
    def test_move_ranges_respect_edges_and_blockers(self):
        board = [0] * 64
        board[8] = 1
        board[10] = -1
        self.assertIn((8, 9), model.legal(board, 1, "adjacent"))
        self.assertIn((8, 9), model.legal(board, 1, "rook"))
        self.assertNotIn((8, 11), model.legal(board, 1, "rook"))
        self.assertIn((8, 16), model.legal(board, 1, "rook"))

        board = [0] * 64
        board[7] = 1
        self.assertNotIn((7, 8), model.legal(board, 1, "rook"))
        board = [0] * 64
        board[9] = 1
        self.assertNotIn((9, 16), model.legal(board, 1, "rook"))
        self.assertIn((9, 17), model.legal(board, 1, "rook"))

    def test_move_captures_one_and_multiple_opponents(self):
        board = [0] * 64
        board[9], board[11], board[12] = 1, -1, 1
        self.assertEqual(model.move(board, 1, 9, 10), 1)
        self.assertEqual(board[11], 0)

        board = [0] * 64
        board[27], board[29], board[30] = 1, -1, 1
        board[20], board[12] = -1, 1
        self.assertEqual(model.move(board, 1, 27, 28), 2)
        self.assertEqual(board[20], 0)
        self.assertEqual(board[29], 0)
        self.assertEqual(board[28], 1)

    def test_initial_positions_are_paired_and_conserve_piece_counts(self):
        for seed in range(10):
            board, _ = model.initial(seed)
            self.assertEqual(board, model.initial(seed)[0])
            self.assertEqual((board.count(1), board.count(-1)), (30, 30))
            self.assertTrue(all(board[index] == 0 for index in model.CENTER))

    def test_repeated_play_is_reproducible_and_censoring_is_explicit(self):
        self.assertEqual(model.play(17, "adjacent", cap=25), model.play(17, "adjacent", cap=25))
        capped = model.play(17, "adjacent", cap=0)
        self.assertEqual(capped["movement_turns"], 0)
        self.assertEqual(capped["end_reason"], "turn_cap")
        self.assertTrue(capped["censored"])
        self.assertEqual(capped["candidate_winner_if_elimination_rule"], "undetermined")

        for mode in model.MODES:
            row = model.play(17, mode, cap=20)
            self.assertEqual(row["censored"], row["end_reason"] == "turn_cap")
            self.assertEqual(
                row["white_remaining"] + row["black_remaining"],
                60 - row["white_captures"] - row["black_captures"],
            )

        terminal = model.play(54, "adjacent", cap=20)
        self.assertEqual(terminal["movement_turns"], 1)
        self.assertEqual(terminal["end_reason"], "no_legal_move")
        self.assertFalse(terminal["censored"])
        self.assertEqual(terminal["candidate_winner_if_elimination_rule"], "undetermined")


if __name__ == "__main__":
    unittest.main()
