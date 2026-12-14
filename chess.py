from board import board
from notation import convB, convW, listCopy, parseMove, wb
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
    "parseMove",
    "player",
    "wb",
]


def main():
    b = board()
    b.makeBoard(8, 8)
    bd = b.board
    players = (player("w"), player("b"))
    p = 0
    while True:
        game_status = b.getGameStatus(players, p)
        players[p].check = game_status in ("check", "checkmate")
        king = b.findKing(players[p].colour)
        if king is not None:
            king.check = players[p].check

        if game_status == "checkmate":
            print("Checkmate: {} wins.".format(players[1 - p].colour))
            break
        if game_status == "stalemate":
            print("Stalemate: the game is a draw.")
            break
        if game_status == "check":
            print("Check!")

        b.displaySingleBoard(players[p].colour)
        if not p:
            b.pM = [[], []]

        while True:
            m = input("Enter a move in the format 'm0m1': ").strip()
            parsed_move = parseMove(m, players[p].colour)
            if parsed_move is False:
                print("Invalid move. Use coordinates with files a-h and ranks 1-8.")
                continue

            (oY, oX), (destination_y, destination_x) = parsed_move
            print("wop", oY, oX)
            moving_piece = bd[oY][oX]
            if moving_piece == b.empty:
                print("Invalid move. There is no piece on that square.")
                continue
            if moving_piece.preCheck(
                m[2:], m[:2], players, p, bd, b
            ):
                break
            print("Invalid move. Try again.")

        moved_piece = b.board[destination_y][destination_x]
        b.expireEnPassantRights(moved_piece)
        b.updateVis(players, p)
        b.displaySingleBoard(players[p].colour)
        b.flipBoard()
        p = 1 - p
        print(p)
    input()


if __name__ == "__main__":
    main()