import unittest

from board import board
from pieces import King, Queen, Rook
from player import player


class StalemateTests(unittest.TestCase):
    def setUp(self):
        self.game_board = board()
        self.game_board.board = [
            [self.game_board.empty for _ in range(8)] for _ in range(8)
        ]
        self.players = (player("w"), player("b"))

    def test_detects_stalemate(self):
        self.game_board.board[7][7] = King(7, 7, "w")
        self.game_board.board[5][5] = King(5, 5, "b")
        self.game_board.board[5][6] = Queen(5, 6, "b")

        self.assertFalse(self.game_board.isInCheck("w"))
        self.assertTrue(self.game_board.isStalemate(self.players, 0))

    def test_detects_stalemate_for_black(self):
        self.game_board.board[7][7] = King(7, 7, "b")
        self.game_board.board[5][5] = King(5, 5, "w")
        self.game_board.board[5][6] = Queen(5, 6, "w")

        self.assertFalse(self.game_board.isInCheck("b"))
        self.assertTrue(self.game_board.isStalemate(self.players, 1))

    def test_position_in_check_is_not_stalemate(self):
        self.game_board.board[7][7] = King(7, 7, "w")
        self.game_board.board[5][5] = King(5, 5, "b")
        self.game_board.board[7][0] = Rook(7, 0, "b")

        self.assertTrue(self.game_board.isInCheck("w"))
        self.assertFalse(self.game_board.isStalemate(self.players, 0))

    def test_starting_position_has_legal_moves(self):
        self.game_board.makeBoard(8, 8)

        self.assertTrue(self.game_board.hasLegalMove(self.players, 0))
        self.assertFalse(self.game_board.isStalemate(self.players, 0))

    def test_move_search_preserves_board_and_en_passant_rights(self):
        self.game_board.makeBoard(8, 8)
        pawn = self.game_board.board[6][0]
        pawn.can_be_captured_en_passant = True
        original_board = [row[:] for row in self.game_board.board]

        self.assertTrue(self.game_board.hasLegalMove(self.players, 0))

        self.assertEqual(self.game_board.board, original_board)
        self.assertTrue(pawn.can_be_captured_en_passant)


if __name__ == "__main__":
    unittest.main()
