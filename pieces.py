from notation import listCopy, wb


EMPTY = "   "


class ChessPiece:
    def __init__(self, row, column, colour):
        self.xpos = column
        self.ypos = row
        self.colour = colour
        self.sym = ""

    def move(self, row, column, board_grid):
        print(row, column)
        print(self.ypos, self.xpos)
        print(board_grid[row][column], board_grid[self.ypos][self.xpos])
        piece = board_grid[self.ypos][self.xpos]
        board_grid[self.ypos][self.xpos] = EMPTY
        board_grid[row][column] = piece
        self.ypos = row
        self.xpos = column

    def preCheck(
        self, destination, origin_notation, players, player_index, board_grid, game_board
    ):
        board_grid = game_board.board
        active_colour = players[player_index].colour
        destination_position = wb(active_colour, destination)
        if destination == origin_notation or not destination_position:
            return False
        if active_colour != board_grid[self.ypos][self.xpos].colour:
            return False

        row, column = destination_position
        original_board = listCopy(board_grid)
        original_position = (self.ypos, self.xpos)
        captured_piece = board_grid[row][column]
        if captured_piece != EMPTY and (
            captured_piece.colour == active_colour or isinstance(captured_piece, King)
        ):
            return False

        pawn_state = None
        if isinstance(self, Pawn):
            pawn_state = (self.has_moved, self.can_be_captured_en_passant)

        en_passant = isinstance(self, Pawn) and game_board.isEnPassantMove(
            self, row, column
        )
        if en_passant:
            board_grid[row + 1][column] = EMPTY
            self.move(row, column, board_grid)
            move_result = "Pawn"
        elif isinstance(self, King):
            move_result = self.checkMove(
                row, column, board_grid, game_board, players, player_index
            )
        else:
            move_result = self.checkMove(row, column, board_grid)

        if not move_result:
            board_grid[:] = original_board
            game_board.updatePos()
            if pawn_state is not None:
                self.has_moved, self.can_be_captured_en_passant = pawn_state
            return False

        game_board.updatePos()
        if game_board.isInCheck(active_colour):
            board_grid[:] = original_board
            game_board.updatePos()
            if pawn_state is not None:
                self.has_moved, self.can_be_captured_en_passant = pawn_state
            king = game_board.findKing(active_colour)
            players[player_index].check = game_board.isInCheck(active_colour)
            if king is not None:
                king.check = players[player_index].check
            return False

        game_board.updateCastlingRights(
            players,
            player_index,
            self,
            original_position,
            captured_piece,
            (row, column),
        )
        players[player_index].check = False
        game_board.updateVis(players, player_index)
        print(
            move_result,
            " moves from " + origin_notation + " to " + destination,
        )
        return True

    def enPassant(self, row, column, board_grid):
        if row + 1 <= 7:
            adjacent_piece = board_grid[row + 1][column]
            if (
                adjacent_piece != EMPTY
                and adjacent_piece.sym == " P "
                and adjacent_piece.can_be_captured_en_passant
                and adjacent_piece != board_grid[self.ypos][self.xpos]
            ):
                board_grid[row + 1][column] = EMPTY
                return True
        return False

    def checkMove(self, row, column, board_grid):
        raise NotImplementedError("This method should be overridden by subclasses")

    def posMoves(self, game_board, board_grid, players, player_index):
        raise NotImplementedError("This method should be overridden by subclasses")

    def __repr__(self):
        return self.sym


class Pawn(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " P "
        self.has_moved = False
        self.can_be_captured_en_passant = False

    def checkMove(self, row, column, board_grid, capture_only=False):
        if self.can_be_captured_en_passant:
            self.can_be_captured_en_passant = False

        destination = board_grid[row][column]
        current_piece = board_grid[self.ypos][self.xpos]
        if destination != EMPTY and not capture_only:
            if destination.colour == current_piece.colour:
                return False

        # These row offsets reflect the board's orientation and pawn movement rules.
        if (
            board_grid[self.ypos - 1][self.xpos] == EMPTY
            or board_grid[self.ypos - 2][self.xpos] == EMPTY
        ):
            if (
                board_grid[row + 2][column] == current_piece
                and not self.has_moved
            ):
                if not capture_only:
                    self.has_moved = True
                    self.can_be_captured_en_passant = True
                return self.promote(row, column, board_grid, capture_only)
            elif board_grid[row + 1][column] == current_piece:
                if not self.has_moved and not capture_only:
                    self.has_moved = True
                return self.promote(row, column, board_grid, capture_only)

        if self.ypos - row == 1 and abs(self.xpos - column) == 1:
            if destination != EMPTY and destination.colour != current_piece.colour:
                return self.promote(row, column, board_grid, capture_only)
        return False

    def promote(self, row, column, board_grid, capture_only):
        if not capture_only:
            self.move(row, column, board_grid)
        if self.ypos == 0:
            promotion_choice = input(
                "Enter what you want to promote to(N, B, R, anything else for Q): "
            ).upper().strip()
            promoted_piece_types = {
                "N": Knight,
                "B": Bishop,
                "R": Rook,
            }
            piece_type = promoted_piece_types.get(promotion_choice, Queen)
            board_grid[self.ypos][self.xpos] = piece_type(
                self.xpos, self.ypos, self.colour
            )
        return "Pawn"

    def posMoves(self, game_board, board_grid, players, player_index):
        candidate_moves = [
            (self.ypos - 1, self.xpos - 1),
            (self.ypos - 1, self.xpos + 1),
            (self.ypos - 1, self.xpos),
            (self.ypos - 2, self.xpos),
        ]
        if board_grid[self.ypos][self.xpos].colour == players[player_index].colour:
            for row, column in candidate_moves:
                if row < 0 or row > 7 or column < 0 or column > 7:
                    continue
                if self.checkMove(row, column, board_grid, True):
                    game_board.pM[player_index].append((row, column))


class Knight(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " N "

    def checkMove(self, row, column, board_grid, capture_only=False):
        if row - self.ypos == 0 or column - self.xpos == 0:
            return False

        # The squared row and column offsets sum to 5 for every L-shaped move.
        if abs(((row - self.ypos) ** 2) + ((column - self.xpos) ** 2)) == 5:
            print("knight pass")
            destination = board_grid[row][column]
            current_piece = board_grid[self.ypos][self.xpos]
            if destination != EMPTY and destination.colour == current_piece.colour:
                return False
            if not capture_only:
                self.move(row, column, board_grid)
            return "Knight"

    def posMoves(self, game_board, board_grid, players, player_index):
        offsets = [1, -1, 2, -2]
        candidate_moves = [
            (self.ypos + row_offset, self.xpos + column_offset)
            for row_offset in offsets
            for column_offset in offsets
        ]
        for row, column in candidate_moves:
            if row < 0 or row > 7 or column < 0 or column > 7:
                continue
            if self.colour != players[player_index].colour:
                continue
            if self.checkMove(row, column, board_grid, True):
                game_board.pM[player_index].append((row, column))


class Bishop(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " B "

    def checkMove(self, row, column, board_grid, capture_only=False):
        if abs(row - self.ypos) == abs(column - self.xpos):
            row_step = int((row - self.ypos) / abs(row - self.ypos))
            column_step = int((column - self.xpos) / abs(column - self.xpos))
            current_column = self.xpos + column_step

            # Walk the diagonal; only an opposing piece on the destination is capturable.
            for current_row in range(
                self.ypos + row_step, row + row_step, row_step
            ):
                if board_grid[current_row][current_column] != EMPTY:
                    piece = board_grid[current_row][current_column]
                    current_piece = board_grid[self.ypos][self.xpos]
                    if piece.colour == current_piece.colour or (
                        current_row != row and current_column != column
                    ):
                        return False
                    break
                current_column += column_step

            if not capture_only:
                self.move(row, column, board_grid)
            return "Bishop"
        return False

    def posMoves(self, game_board, board_grid, players, player_index):
        # Choose a consistent outward direction so the loop can check all four diagonals.
        row_step = int(((7 - self.ypos) - self.ypos) / abs((7 - self.ypos) - self.ypos))
        column_step = int(
            ((7 - self.xpos) - self.xpos) / abs((7 - self.xpos) - self.xpos)
        )
        current_column = self.xpos + column_step
        directions_finished = [False, False, False, False]
        distance = 1

        for row in range(
            self.ypos + row_step, (7 - self.ypos) + row_step, row_step
        ):
            directions_finished[0] = self.checkPosM(
                game_board, board_grid, row, current_column,
                directions_finished[0], players, player_index
            )
            directions_finished[1] = self.checkPosM(
                game_board, board_grid, row + ((-2 * distance) * row_step),
                current_column, directions_finished[1], players, player_index
            )
            directions_finished[2] = self.checkPosM(
                game_board, board_grid, row + ((-2 * distance) * row_step),
                current_column + ((-2 * distance) * column_step),
                directions_finished[2], players, player_index
            )
            directions_finished[3] = self.checkPosM(
                game_board, board_grid, row,
                current_column + ((-2 * distance) * column_step),
                directions_finished[3], players, player_index
            )
            current_column += column_step
            distance += 1

    def checkPosM(
        self, game_board, board_grid, row, column, direction_finished,
        players, player_index
    ):
        if direction_finished:
            return True
        if row < 0 or column < 0 or row > 7 or column > 7:
            return True
        if (row, column) == (self.ypos, self.xpos):
            return True
        if self.colour != players[player_index].colour:
            return True
        if self.checkMove(row, column, board_grid, True):
            game_board.pM[player_index].append((row, column))
            return False
        return True


class Rook(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " R "

    def checkMove(self, row, column, board_grid, capture_only=False):
        if row - self.ypos == 0 or column - self.xpos == 0:
            if column != self.xpos:
                column_step = int((column - self.xpos) / abs(column - self.xpos))
                for current_column in range(
                    self.xpos + column_step, column + column_step, column_step
                ):
                    if board_grid[row][current_column] != EMPTY:
                        piece = board_grid[row][current_column]
                        current_piece = board_grid[self.ypos][self.xpos]
                        if piece.colour == current_piece.colour or (
                            current_column != column
                        ):
                            return False
                        break
            elif row != self.ypos:
                row_step = int((row - self.ypos) / abs(row - self.ypos))
                for current_row in range(
                    self.ypos + row_step, row + row_step, row_step
                ):
                    if board_grid[current_row][column] != EMPTY:
                        piece = board_grid[current_row][column]
                        current_piece = board_grid[self.ypos][self.xpos]
                        if piece.colour == current_piece.colour or current_row != row:
                            return False
                        break
            if not capture_only:
                self.move(row, column, board_grid)
            return "Rook"

    def posMoves(self, game_board, board_grid, players, player_index):
        candidate_moves = []
        for offset in range(8):
            candidate_moves.extend(
                (
                    (self.ypos + offset, self.xpos),
                    (self.ypos - offset, self.xpos),
                    (self.ypos, self.xpos + offset),
                    (self.ypos, self.xpos - offset),
                )
            )

        for row, column in candidate_moves:
            if row < 0 or column < 0 or row > 7 or column > 7:
                continue
            if (row, column) == (self.ypos, self.xpos):
                continue
            if self.colour != players[player_index].colour:
                continue
            if self.checkMove(row, column, board_grid, True):
                game_board.pM[player_index].append((row, column))


class Queen(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " Q "
        self.rook = Rook(self.ypos, self.xpos, self.colour)
        self.bishop = Bishop(self.ypos, self.xpos, self.colour)

    def checkMove(self, row, column, board_grid, capture_only=False):
        if self.rook.checkMove(row, column, board_grid, capture_only):
            if not capture_only:
                self.ypos, self.xpos = self.rook.ypos, self.rook.xpos
                self.bishop.ypos, self.bishop.xpos = self.rook.ypos, self.rook.xpos
            return "Queen"
        if self.bishop.checkMove(row, column, board_grid, capture_only):
            if not capture_only:
                self.ypos, self.xpos = self.bishop.ypos, self.bishop.xpos
                self.rook.ypos, self.rook.xpos = self.bishop.ypos, self.bishop.xpos
            return "Queen"

    def posMoves(self, game_board, board_grid, players, player_index):
        self.rook.posMoves(game_board, board_grid, players, player_index)
        self.bishop.posMoves(game_board, board_grid, players, player_index)


class King(ChessPiece):
    def __init__(self, row, column, colour):
        super().__init__(row, column, colour)
        self.sym = " K "
        self.check = False

    def checkMove(self, row, column, board_grid, game_board, players, player_index):
        if row == self.ypos and abs(column - self.xpos) == 2:
            if game_board.canCastle(self, column, players, player_index):
                game_board.castleKing(self, column, players[player_index].colour)
                return "King"
            return False

        if max(abs(row - self.ypos), abs(column - self.xpos)) != 1:
            return False
        self.move(row, column, board_grid)
        return "King"

    def posMoves(self, game_board, board_grid, players, player_index):
        if self.colour == players[player_index].colour:
            self.check = game_board.isInCheck(self.colour)
            players[player_index].check = self.check
