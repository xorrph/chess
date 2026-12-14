import unittest

from board import board
from pieces import King, Queen, Rook
from player import player


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.game_board = board()
        self.game_board.board = [
            [self.game_board.empty for _ in range(8)] for _ in range(8)
        ]
        self.players = (player("w"), player("b"))

    def test_pinned_rook_cannot_move_off_the_king_file(self):
        self.game_board.board[7][4] = King(7, 4, "w")
        self.game_board.board[6][4] = Rook(6, 4, "w")
        self.game_board.board[0][4] = Rook(0, 4, "b")
        self.game_board.board[0][0] = King(0, 0, "b")
        rook = self.game_board.board[6][4]

        self.assertFalse(self.game_board.isInCheck("w"))
        self.assertFalse(
            rook.preCheck(
                "d2", "e2", self.players, 0,
                self.game_board.board, self.game_board
            )
        )
        self.assertIs(self.game_board.board[6][4], rook)
        self.assertEqual(self.game_board.board[6][3], self.game_board.empty)

        self.assertTrue(
            rook.preCheck(
                "e3", "e2", self.players, 0,
                self.game_board.board, self.game_board
            )
        )

    def test_game_status_distinguishes_check_from_checkmate(self):
        white_king = King(7, 7, "w")
        black_king = King(5, 5, "b")
        self.game_board.board[7][7] = white_king
        self.game_board.board[5][5] = black_king
        self.game_board.board[6][6] = Queen(6, 6, "b")

        self.assertEqual(self.game_board.getGameStatus(self.players, 0), "checkmate")

        self.game_board.board[5][5] = self.game_board.empty
        self.game_board.board[0][0] = King(0, 0, "b")
        self.assertEqual(self.game_board.getGameStatus(self.players, 0), "check")

    def test_move_gives_check_after_the_board_flips_for_the_opponent(self):
        self.game_board.board[7][4] = King(7, 4, "w")
        self.game_board.board[0][4] = King(0, 4, "b")
        rook = Rook(2, 4, "w")
        self.game_board.board[2][4] = rook

        self.assertTrue(
            rook.preCheck(
                "e7", "e6", self.players, 0,
                self.game_board.board, self.game_board
            )
        )
        self.game_board.expireEnPassantRights(
            self.game_board.board[1][4]
        )
        self.game_board.flipBoard()

        self.assertEqual(self.game_board.getGameStatus(self.players, 1), "check")


if __name__ == "__main__":
    unittest.main()
