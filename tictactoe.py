"""
Tic Tac Toe Player
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    count_x = 0
    count_o = 0

    # Count how many X's and O's are on the board
    for i in range(3):
        for j in range(3):
            if board[i][j] == X:
                count_x += 1
            elif board[i][j] == O:
                count_o += 1

    # X always goes first. If there are more X's, it's O's turn.
    if count_x > count_o:
        return O
    else:
        return X


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    possible_moves = set()

    # Find all empty spots on the board
    for i in range(3):
        for j in range(3):
            if board[i][j] == EMPTY:
                possible_moves.add((i, j))

    return possible_moves


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    i, j = action

    # Check if the move is valid
    if i < 0 or i > 2 or j < 0 or j > 2:
        raise Exception("Invalid move: out of bounds")
    if board[i][j] != EMPTY:
        raise Exception("Invalid move: cell is already taken")

    # Make a copy of the board so we don't change the original
    new_board = copy.deepcopy(board)

    # Figure out whose turn it is and place their piece
    turn = player(board)
    new_board[i][j] = turn

    return new_board


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    # Check all 3 rows
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] and board[i][0] != EMPTY:
            return board[i][0]

    # Check all 3 columns
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] != EMPTY:
            return board[0][j]

    # Check the two diagonals
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] != EMPTY:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] != EMPTY:
        return board[0][2]

    # If nobody has won yet
    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    # If someone won, the game is over
    if winner(board) is not None:
        return True

    # If the board is full (no empty spaces), the game is over
    for i in range(3):
        for j in range(3):
            if board[i][j] == EMPTY:
                return False

    return True


def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    win = winner(board)
    if win == X:
        return 1
    elif win == O:
        return -1
    else:
        return 0


def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    # If the game is already over, there are no moves to make
    if terminal(board):
        return None

    current_player = player(board)

    # X wants the highest score, O wants the lowest score
    if current_player == X:
        best_score = -2  # Start lower than the lowest possible score
        best_move = None

        for move in actions(board):
            new_board = result(board, move)
            # O will play next, so we look at the minimum score
            score = min_value(new_board)
            if score > best_score:
                best_score = score
                best_move = move

        return best_move

    else:  # current_player == O
        best_score = 2  # Start higher than the highest possible score
        best_move = None

        for move in actions(board):
            new_board = result(board, move)
            # X will play next, so we look at the maximum score
            score = max_value(new_board)
            if score < best_score:
                best_score = score
                best_move = move

        return best_move


def max_value(board):
    """
    Helper function to find the highest score X can get.
    """
    if terminal(board):
        return utility(board)

    highest = -2
    for move in actions(board):
        new_board = result(board, move)
        score = min_value(new_board)
        if score > highest:
            highest = score

    return highest


def min_value(board):
    """
    Helper function to find the lowest score O can get.
    """
    if terminal(board):
        return utility(board)

    lowest = 2
    for move in actions(board):
        new_board = result(board, move)
        score = max_value(new_board)
        if score < lowest:
            lowest = score

    return lowest