# Payoff Matrices for Point Allocation Game

# Matrix 1: Constant payoff difference
MATRIX_1 = {
    'a': {'player': 5, 'opponent': 7},
    'b': {'player': 4, 'opponent': 2},
    'c': {'player': 1, 'opponent': -1},
    'd': {'player': -3, 'opponent': -5}
}

# Matrix 2: Increasing payoff difference
MATRIX_2 = {
    'a': {'player': 5, 'opponent': 7},
    'b': {'player': 4, 'opponent': 1},
    'c': {'player': 2, 'opponent': -2},
    'd': {'player': -1, 'opponent': -6}
}

# Matrix 3: Decreasing payoff difference
MATRIX_3 = {
    'a': {'player': 5, 'opponent': 9},
    'b': {'player': 4, 'opponent': 1},
    'c': {'player': 1, 'opponent': -1},
    'd': {'player': -3, 'opponent': -4}
}

# Dictionary to access matrices by number
MATRICES = {
    1: MATRIX_1,
    2: MATRIX_2,
    3: MATRIX_3
}

def get_matrix(matrix_num):
    """Get payoff matrix by number"""
    return MATRICES.get(matrix_num)

