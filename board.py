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


