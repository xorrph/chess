from pieces import Bishop, King, Knight, Pawn, Queen, Rook


class board():
    def __init__(self):
        self.board = []
        self.pM = [[],[]]#contains two lists for possible white moves and possible black moves, access using the p value
        self.empty = "   "

    def makeBoard(self, width, length):
        self.board = [[self.empty] * width for _ in range(length)]
        self.initPieces()

    def initPieces(self):
        if len(self.board) != 8 or any(len(row) != 8 for row in self.board):
            raise ValueError("A chess board must have 8 rows and 8 columns.")

        back_rank = (Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook)
        for column, piece_type in enumerate(back_rank):
            self.board[0][column] = piece_type(0, column, "b")
            self.board[1][column] = Pawn(1, column, "b")
            self.board[6][column] = Pawn(6, column, "w")
            self.board[7][column] = piece_type(7, column, "w")

    def isStalemate(self, players, player_index):
        active_colour = players[player_index].colour
        if self.isInCheck(active_colour):
            return False
        return not self.hasLegalMove(players, player_index)

    def getGameStatus(self, players, player_index):
        active_colour = players[player_index].colour
        is_in_check = self.isInCheck(active_colour)
        if not self.hasLegalMove(players, player_index):
            return "checkmate" if is_in_check else "stalemate"
        return "check" if is_in_check else None

    def expireEnPassantRights(self, moved_piece):
        for row in self.board:
            for piece in row:
                if isinstance(piece, Pawn) and piece is not moved_piece:
                    piece.can_be_captured_en_passant = False

    def updateCastlingRights(
        self, players, player_index, moved_piece, origin, captured_piece, capture_position
    ):
        active_player = players[player_index]
        active_colour = active_player.colour

        if isinstance(moved_piece, King):
            active_player.can_castle_kingside = False
            active_player.can_castle_queenside = False
        elif isinstance(moved_piece, Rook) and origin[0] == 7:
            kingside_rook_column = 7 if active_colour == "w" else 0
            queenside_rook_column = 0 if active_colour == "w" else 7
            if origin[1] == kingside_rook_column:
                active_player.can_castle_kingside = False
            elif origin[1] == queenside_rook_column:
                active_player.can_castle_queenside = False

        if not isinstance(captured_piece, Rook) or capture_position[0] != 0:
            return

        captured_player = None
        for player in players:
            if player.colour == captured_piece.colour:
                captured_player = player
                break
        if captured_player is None:
            return

        # The opponent is on the far rank, whose files are reversed for black's turn.
        kingside_rook_column = 0 if active_colour == "b" else 7
        queenside_rook_column = 7 if active_colour == "b" else 0
        if capture_position[1] == kingside_rook_column:
            captured_player.can_castle_kingside = False
        elif capture_position[1] == queenside_rook_column:
            captured_player.can_castle_queenside = False

    def isInCheck(self, colour):
        king = self.findKing(colour)
        if king is None:
            return False

        attacking_colour = "b" if colour == "w" else "w"
        return self.isSquareAttacked(
            king.ypos, king.xpos, attacking_colour, colour
        )

    def hasLegalMove(self, players, player_index):
        active_colour = players[player_index].colour
        for row in range(8):
            for column in range(8):
                piece = self.board[row][column]
                if piece == self.empty or piece.colour != active_colour:
                    continue

                for target_row in range(8):
                    for target_column in range(8):
                        if (target_row, target_column) == (row, column):
                            continue

                        target = self.board[target_row][target_column]
                        if target != self.empty and target.colour == active_colour:
                            continue
                        if isinstance(target, King):
                            continue

                        en_passant = self.isEnPassantMove(
                            piece, target_row, target_column
                        )
                        if isinstance(piece, Pawn):
                            if target_row != piece.ypos - 1:
                                continue
                            if target_column == piece.xpos:
                                if target != self.empty:
                                    continue
                            elif target == self.empty and not en_passant:
                                continue

                            previous_en_passant_state = (
                                piece.can_be_captured_en_passant
                            )
                            move_is_valid = piece.checkMove(
                                target_row, target_column, self.board, True
                            )
                            piece.can_be_captured_en_passant = (
                                previous_en_passant_state
                            )
                            if not move_is_valid and not en_passant:
                                continue
                        elif isinstance(piece, King):
                            if row == target_row and abs(target_column - column) == 2:
                                if self.canCastle(
                                    piece, target_column, players, player_index
                                ):
                                    return True
                                continue
                            if (
                                abs(target_row - row) > 1
                                or abs(target_column - column) > 1
                            ):
                                continue
                        elif not piece.checkMove(
                            target_row, target_column, self.board, True
                        ):
                            continue

                        captured_position = (
                            (target_row + 1, target_column)
                            if en_passant
                            else (target_row, target_column)
                        )
                        if self.moveKeepsKingSafe(
                            piece,
                            target_row,
                            target_column,
                            active_colour,
                            captured_position,
                        ):
                            return True
        return False

    def isEnPassantMove(self, piece, row, column):
        if not isinstance(piece, Pawn):
            return False
        if row != piece.ypos - 1 or abs(column - piece.xpos) != 1:
            return False
        if row + 1 > 7:
            return False

        adjacent_piece = self.board[row + 1][column]
        return (
            adjacent_piece != self.empty
            and isinstance(adjacent_piece, Pawn)
            and adjacent_piece.colour != piece.colour
            and adjacent_piece.can_be_captured_en_passant
        )

    def canCastle(self, king, destination_column, players, player_index):
        active_player = players[player_index]
        active_colour = active_player.colour
        starting_column = 4 if active_colour == "w" else 3
        if king.ypos != 7 or king.xpos != starting_column:
            return False

        direction = 1 if destination_column > king.xpos else -1
        is_kingside = direction == (1 if active_colour == "w" else -1)
        if is_kingside:
            if not active_player.can_castle_kingside:
                return False
            rook_column = 7 if active_colour == "w" else 0
        else:
            if not active_player.can_castle_queenside:
                return False
            rook_column = 0 if active_colour == "w" else 7

        rook = self.board[7][rook_column]
        if not isinstance(rook, Rook) or rook.colour != active_colour:
            return False
        if any(
            self.board[7][column] != self.empty
            for column in range(
                min(king.xpos, rook_column) + 1, max(king.xpos, rook_column)
            )
        ):
            return False
        if self.isInCheck(active_colour):
            return False

        intermediate_column = king.xpos + direction
        if not self.moveKeepsKingSafe(
            king,
            7,
            intermediate_column,
            active_colour,
            (7, intermediate_column),
        ):
            return False
        return self.castleKeepsKingSafe(
            king, rook, destination_column, rook_column, direction, active_colour
        )

    def castleKeepsKingSafe(
        self, king, rook, destination_column, rook_column, direction, active_colour
    ):
        original_board = [row[:] for row in self.board]
        king_position = (king.ypos, king.xpos)
        rook_position = (rook.ypos, rook.xpos)
        rook_destination_column = destination_column - direction

        self.board[king_position[0]][king_position[1]] = self.empty
        self.board[7][rook_column] = self.empty
        self.board[7][destination_column] = king
        self.board[7][rook_destination_column] = rook
        king.ypos, king.xpos = 7, destination_column
        rook.ypos, rook.xpos = 7, rook_destination_column

        opponent_colour = "b" if active_colour == "w" else "w"
        king_is_safe = not self.isSquareAttacked(
            king.ypos, king.xpos, opponent_colour, active_colour
        )

        self.board[:] = original_board
        king.ypos, king.xpos = king_position
        rook.ypos, rook.xpos = rook_position
        return king_is_safe

    def castleKing(self, king, destination_column, active_colour):
        direction = 1 if destination_column > king.xpos else -1
        is_kingside = direction == (1 if active_colour == "w" else -1)
        if is_kingside:
            rook_column = 7 if active_colour == "w" else 0
        else:
            rook_column = 0 if active_colour == "w" else 7

        rook = self.board[7][rook_column]
        rook_destination_column = destination_column - direction
        self.board[7][king.xpos] = self.empty
        self.board[7][rook_column] = self.empty
        self.board[7][destination_column] = king
        self.board[7][rook_destination_column] = rook
        king.ypos, king.xpos = 7, destination_column
        rook.ypos, rook.xpos = 7, rook_destination_column

    def moveKeepsKingSafe(
        self, piece, target_row, target_column, active_colour, captured_position
    ):
        # Test each move on a temporary position so pinned pieces cannot count as legal.
        original_board = [row[:] for row in self.board]
        original_position = (piece.ypos, piece.xpos)
        queen_piece_positions = None
        if isinstance(piece, Queen):
            queen_piece_positions = (
                (piece.rook.ypos, piece.rook.xpos),
                (piece.bishop.ypos, piece.bishop.xpos),
            )

        self.board[original_position[0]][original_position[1]] = self.empty
        self.board[captured_position[0]][captured_position[1]] = self.empty
        self.board[target_row][target_column] = piece
        piece.ypos = target_row
        piece.xpos = target_column
        if isinstance(piece, Queen):
            piece.rook.ypos = target_row
            piece.rook.xpos = target_column
            piece.bishop.ypos = target_row
            piece.bishop.xpos = target_column

        king = self.findKing(active_colour)
        opponent_colour = "b" if active_colour == "w" else "w"
        keeps_king_safe = king is not None and not self.isSquareAttacked(
            king.ypos, king.xpos, opponent_colour, active_colour
        )

        self.board[:] = original_board
        piece.ypos, piece.xpos = original_position
        if queen_piece_positions is not None:
            (piece.rook.ypos, piece.rook.xpos) = queen_piece_positions[0]
            (piece.bishop.ypos, piece.bishop.xpos) = queen_piece_positions[1]
        return keeps_king_safe

    def isSquareAttacked(self, row, column, attacking_colour, active_colour):
        for piece_row in self.board:
            for piece in piece_row:
                if piece == self.empty or piece.colour != attacking_colour:
                    continue

                if isinstance(piece, Pawn):
                    # The board is rotated for each turn, so only the active side moves up.
                    pawn_direction = -1 if piece.colour == active_colour else 1
                    if (
                        row - piece.ypos == pawn_direction
                        and abs(column - piece.xpos) == 1
                    ):
                        return True
                elif isinstance(piece, King):
                    if (
                        max(abs(row - piece.ypos), abs(column - piece.xpos)) == 1
                    ):
                        return True
                elif piece.checkMove(row, column, self.board, True):
                    return True
        return False

    def findKing(self, colour):
        for row in self.board:
            for piece in row:
                if isinstance(piece, King) and piece.colour == colour:
                    return piece
        return None

    def displaySingleBoard(self,user):
        count = 8
        space = "     "
        print("{}'s board: ".format(user))
        w = (space + "A" + space +"B" + space + "C" + space + "D" + space + "E" + space + "F" + space + "G" + space + "H")
        b = (space + "H" + space +"G" + space + "F" + space + "E" + space + "D" + space + "C" + space + "B" + space + "A")
        if user == "w":
            print(w)
            count = 8
        else:
            print(b)
            count = -1
        for row in self.board:
            sRow = []
            for piece in row:
                if piece != self.empty:
                    sRow.append(piece.sym)
                else:
                    sRow.append(self.empty)
            grid = (" | ").join(sRow)
            print("  +" + ("-----+" * 8))
            print(str(abs(count)) + (" | ") + grid + (" | "))
            count -= 1
        print("  +" + ("-----+" * 8))

    def updatePos(self):
        for i in range(8):
            for j in range(8):
                if self.board[i][j] != self.empty:
                    self.board[i][j].ypos = i
                    self.board[i][j].xpos = j
                    if self.board[i][j].sym == " Q ":
                        self.board[i][j].rook.ypos = i
                        self.board[i][j].rook.xpos = j
                        self.board[i][j].bishop.ypos = i
                        self.board[i][j].bishop.xpos = j

    def updateVis(self,players,p):
        for i in range(8):
            for j in range(8):
                if self.board[i][j] != self.empty:
                    if self.board[i][j].sym == " Q " or self.board[i][j].sym == " K ":
                        self.board[i][j].posMoves(self,self.board,players,p)
                        self.pM[0] = list(dict.fromkeys(self.pM[0]))
                        self.pM[1] = list(dict.fromkeys(self.pM[1]))
                        
        
    def flipBoard(self):
        print("########################################################")
        for x in range(4):
            for y in range(8):
                self.board[7-y][7-x],self.board[y][x] = self.board[7-y][7-x],self.board[y][x]
                self.board[y][x],self.board[7-y][7-x] = self.board[7-y][7-x], self.board[y][x]
        self.updatePos()


