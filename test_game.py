import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from chess import main


class FullGameTests(unittest.TestCase):
    def test_fools_mate_finishes_with_black_checkmating_white(self):
        moves = ["a7a9", "f2f3", "e7e5", "g2g4", "d8h4", ""]
        output = io.StringIO()

        with patch("builtins.input", side_effect=moves):
            with redirect_stdout(output):
                main()

        game_output = output.getvalue()
        self.assertIn("Invalid move. Use coordinates with files a-h and ranks 1-8.", game_output)
        self.assertEqual(game_output.count("moves from"), 4)
        self.assertIn("Checkmate: b wins.", game_output)


if __name__ == "__main__":
    unittest.main()
