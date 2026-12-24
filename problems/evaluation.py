"""Evaluation functions for adversarial 2048: estimates of how good a state is for the player,
used where the search stops before the end of the game (part B).

The utility of a terminal state is 1 (the player won) or -1 (it lost). An evaluation must be
strictly between -1 and 1, so that the search always prefers a real win to any estimate, and any
estimate to a real loss.
"""
import math

from problems.game2048 import State, empty_cells, transpose, Board, max_tile


def empty_cells_evaluation(state: State) -> float:
    """Given: the fraction of the cells that are empty. More room means more freedom to move,
    and fewer ways to lose. Always in [0, 1)."""
    b = state.board
    return len(empty_cells(b)) / (len(b) * len(b[0]))


def my_evaluation(state: State) -> float:
    """Your evaluation function: an estimate of how good state is for the player, strictly
    between -1 and 1. Use what you know about the game (experienced 2048 players keep their
    largest tile in a corner and their rows and columns ordered, for example), and make it fast:
    the search calls it at every leaf."""
    #       design it, write it, and explain it in the report. It must work for
    #       boards of any size, and its value must stay strictly between -1 and 1. math.tanh(x)
    #       is strictly between -1 and 1, but rounds to exactly 1.0 (or -1.0) when x is larger
    #       than about 19 (or smaller than -19): scale x first.

    f1 = empty_cells_evaluation

    def f2(state: State) -> float:
        '''number of the combinable pairs and divided by the total number of adjacent cell pairs.'''
        b = state.board
        rows = len(b)
        cols = len(b[0])
        total_adjacent_pairs = rows * (cols - 1) + cols * (rows - 1)

        def count_mergeable_pairs(b: Board) -> int:
            '''count the target pairs and total pairs for a specific board horizontally'''
            score = 0
            for row in b:
                tiles = [tile for tile in row if tile != 0]
                i = 0
                while i < len(tiles) - 1:
                    if tiles[i] == tiles[i + 1]:
                        score += 1
                        i += 2
                    else:
                        i += 1
            return score

        score = count_mergeable_pairs(b) + count_mergeable_pairs(transpose(b))
        return 0.0 if total_adjacent_pairs == 0 else score / total_adjacent_pairs

    def f3(state: State) -> float:
        '''if the max tile is at the corner'''
        b = state.board
        largest = max_tile(b)
        return 1.0 if largest > 0 and largest in [b[0][0], b[0][-1], b[-1][0], b[-1][-1]] else 0.0

    def f4(state: State) -> float:
        '''how sorted it is'''
        b = state.board
        total = sum(sum(row) for row in b)

        def monotonicity_penalty(b: Board) -> int:
            '''count the amplify of the unharmonic monotonic part'''
            increase = 0
            decrease = 0
            for row in b:
                for i in range(len(b[0]) - 1):
                    diff = row[i + 1] - row[i]
                    if diff > 0:
                        increase += diff
                    else:
                        decrease += -diff
            return min(increase, decrease)

        score = monotonicity_penalty(b) + monotonicity_penalty(transpose(b))
        return 1.0 if total == 0 else 1.0 - score / (2 * total)

    F = [f1, f2, f3, f4]
    W = [16, 24, 1, 20]
    EVAL = 0.0
    for i in range(len(F)):
        EVAL += W[i] * F[i](state)

    return 0.99 * EVAL / sum(W)
