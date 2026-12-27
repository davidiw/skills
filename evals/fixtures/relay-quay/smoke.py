from app import Board

board = Board()
board.arrive("bay", 1, 9)
board.arrive("bay", 2, -1)
assert board.total("bay") == 8
