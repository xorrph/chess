from board import board
from notation import convB, convW, listCopy, wb
from pieces import Bishop, ChessPiece, King, Knight, Pawn, Queen, Rook
from player import player

__all__ = [
    "Bishop",
    "ChessPiece",
    "King",
    "Knight",
    "Pawn",
    "Queen",
    "Rook",
    "board",
    "convB",
    "convW",
    "listCopy",
    "main",
    "player",
    "wb",
]


def main():
    b = board()
    b.makeBoard(8, 8)
    bd = b.board
    players = (player("w"), player("b"))
    kings = (bd[7][4], bd[0][4])
    checks = (kings[0].check, kings[1].check)
    p = 0
    while True not in checks:
        b.displaySingleBoard(players[p].colour)
        m = input("Enter a move in the format 'm0m1': ")
        oY, oX = wb(players[p].colour, m[:2])
        print("wop", oY, oX)
        if not p:
            b.pM = [[], []]
        while not bd[oY][oX].preCheck(m[2:], m[:2], players, p, bd, b):
            m = input("Invalid move, enter a move in the format 'm0m1': ")
            oY, oX = wb(players[p].colour, m[:2])
        b.updateVis(players, p)
        b.displaySingleBoard(players[p].colour)
        b.flipBoard()
        p = 1 - p
        if bd[oY][oX] != b.empty:
            if bd[oY][oX].sym == " P " and p == 1:
                bd[oY][oX].can_be_captured_en_passant = False
        print(p)
    input()


if __name__ == "__main__":
    main()