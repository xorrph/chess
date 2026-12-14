import unittest

from notation import convB, convW, parseMove


class NotationTests(unittest.TestCase):
    def test_converts_valid_coordinates_for_both_sides(self):
        self.assertEqual(convW("A1"), (7, 0))
        self.assertEqual(convB("h8"), (7, 0))

    def test_rejects_coordinates_outside_the_board(self):
        for notation in ("a0", "a9", "i1", "a", "", "a10", None):
            with self.subTest(notation=notation):
                self.assertFalse(convW(notation))
                self.assertFalse(convB(notation))

    def test_rejects_malformed_or_out_of_range_moves(self):
        for move in ("a7a9", "a7", "a7i8", "a7a0", "", None):
            with self.subTest(move=move):
                self.assertFalse(parseMove(move, "b"))

    def test_parses_valid_moves(self):
        self.assertEqual(parseMove("a7a8", "b"), ((6, 7), (7, 7)))
        self.assertFalse(parseMove("a7a9", "b"))


if __name__ == "__main__":
    unittest.main()
