import unittest

from board import board
from pieces import Bishop, King, Rook
from player import player


class CastlingTests(unittest.TestCase):
    def make_castling_position(self, colour):
        game_board = board()
        game_board.board = [
            [game_board.empty for _ in range(8)] for _ in range(8)
        ]
        players = (player("w"), player("b"))

        if colour == "w":
            king = King(7, 4, "w")
            game_board.board[0][4] = King(0, 4, "b")
        else:
            king = King(7, 3, "b")
            game_board.board[0][3] = King(0, 3, "w")

        game_board.board[7][king.xpos] = king
        game_board.board[7][0] = Rook(7, 0, colour)
        game_board.board[7][7] = Rook(7, 7, colour)
        return game_board, players, king

    def test_castles_on_both_sides_for_both_players(self):
        cases = (
            ("w", 0, "e1", "g1", 6, 5),
            ("w", 0, "e1", "c1", 2, 3),
            ("b", 1, "e8", "g8", 1, 2),
            ("b", 1, "e8", "c8", 5, 4),
        )
        for colour, player_index, origin, destination, king_column, rook_column in cases:
            with self.subTest(colour=colour, destination=destination):
                game_board, players, king = self.make_castling_position(colour)

                self.assertTrue(
                    king.preCheck(
                        destination, origin, players, player_index,
                        game_board.board, game_board
                    )
                )
                self.assertIs(game_board.board[7][king_column], king)
                self.assertIsInstance(game_board.board[7][rook_column], Rook)
                self.assertFalse(players[player_index].can_castle_kingside)
                self.assertFalse(players[player_index].can_castle_queenside)

    def test_castling_is_blocked_by_a_piece_or_an_attacked_transit_square(self):
        game_board, players, king = self.make_castling_position("w")
        game_board.board[7][5] = Bishop(7, 5, "w")
        self.assertFalse(game_board.canCastle(king, 6, players, 0))

        game_board.board[7][5] = game_board.empty
        game_board.board[0][5] = Rook(0, 5, "b")
        self.assertFalse(game_board.canCastle(king, 6, players, 0))

    def test_moving_a_rook_removes_its_castling_right(self):
        game_board, players, _ = self.make_castling_position("w")
        rook = game_board.board[7][7]

        self.assertTrue(
            rook.preCheck("h2", "h1", players, 0, game_board.board, game_board)
        )
        self.assertFalse(players[0].can_castle_kingside)
        self.assertTrue(players[0].can_castle_queenside)

    def test_capturing_a_rook_removes_its_castling_right(self):
        game_board, players, _ = self.make_castling_position("w")
        game_board.board[1][7] = Rook(1, 7, "w")
        game_board.board[0][7] = Rook(0, 7, "b")
        capturing_rook = game_board.board[1][7]

        self.assertTrue(
            capturing_rook.preCheck(
                "h8", "h7", players, 0, game_board.board, game_board
            )
        )
        self.assertFalse(players[1].can_castle_kingside)
        self.assertTrue(players[1].can_castle_queenside)

    def test_black_capturing_white_rook_uses_black_board_orientation(self):
        game_board, players, _ = self.make_castling_position("b")
        game_board.board[1][0] = Rook(1, 0, "b")
        game_board.board[0][0] = Rook(0, 0, "w")
        capturing_rook = game_board.board[1][0]

        self.assertTrue(
            capturing_rook.preCheck(
                "h1", "h2", players, 1, game_board.board, game_board
            )
        )
        self.assertFalse(players[0].can_castle_kingside)
        self.assertTrue(players[0].can_castle_queenside)


if __name__ == "__main__":
    unittest.main()
