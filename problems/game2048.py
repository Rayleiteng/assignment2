"""Adversarial 2048: the game of 2048, in which the new tiles are placed by an opponent.

The board has R rows and C columns. Each cell is empty (0) or holds a tile: a power of 2.

The PLAYER moves: up, down, left or right. All the tiles slide as far as they can in that
direction, and two tiles of the same value that meet merge into one tile of twice the value.
A tile made by a merge does not merge again in the same move. A move is legal only if it changes
the board. Each merge earns the value of the new tile as points (the score of the original game).

Then the COMPUTER places a new tile, a 2 or a 4, in an empty cell. In the original game the cell
and the tile are random; here, the computer chooses them, as an opponent.

The player wins when it makes a tile of the target value, and loses when it cannot move.

Part A of the assignment: slide_row, slide, player_moves, computer_moves, and four methods of
Adversarial2048. The rest is given.
"""
from dataclasses import dataclass
from typing import Union

from core.game import Game

Row = tuple[int, ...]
Board = tuple[Row, ...]              # the rows, from the top; 0 is an empty cell
Placement = tuple[int, int, int]     # (row, column, tile): the computer puts tile in that cell
Action = Union[str, Placement]       # a move of the player ("up"...), or a placement of the computer

DIRECTIONS = ("up", "down", "left", "right")


# ------------------------------------------------------------------ given: boards

def board(text: str) -> Board:
    """A board from text: rows separated by '/', cells by spaces, '.' for an empty cell.
    For example board("2 . 4 / . . 2") has two rows and three columns."""
    return tuple(tuple(0 if cell == "." else int(cell) for cell in row.split()) for row in text.split("/"))


def empty_board(rows: int, cols: int) -> Board:
    return tuple((0,) * cols for _ in range(rows))


def transpose(b: Board) -> Board:
    """The board with its rows and columns exchanged: its columns become rows."""
    return tuple(zip(*b))


def max_tile(b: Board) -> int:
    return max(max(row) for row in b)


def empty_cells(b: Board) -> list[tuple[int, int]]:
    """The empty cells (row, column), row by row from the top, and from the left in each row."""
    return [(r, c) for r, row in enumerate(b) for c, tile in enumerate(row) if tile == 0]


def place(b: Board, placement: Placement) -> Board:
    """The board with a new tile in an empty cell."""
    r, c, tile = placement
    assert b[r][c] == 0, f"cell ({r}, {c}) is not empty"
    return tuple(row[:c] + (tile,) + row[c + 1:] if i == r else row for i, row in enumerate(b))


def show(b: Board) -> str:
    """The board as text, one row per line."""
    width = max(len(str(max_tile(b))), 1)
    return "\n".join(" ".join(f"{tile if tile else '.':>{width}}" for tile in row) for row in b)


# ------------------------------------------------------------------ part A: the moves

def slide_row(row: Row) -> tuple[Row, int]:
    """The row after its tiles slide toward its start (index 0), as in a move to the left, and
    the points earned. For example:
        (2, 0, 2, 4) -> ((4, 4, 0, 0), 4)
        (2, 2, 2, 2) -> ((4, 4, 0, 0), 8)    each tile merges at most once
        (4, 4, 8, 0) -> ((8, 8, 0, 0), 8)    the new 8 does not merge with the old one
    """
    # TODO: keep the tiles in order without the empty cells; then go through them
    #       from the start, merging a tile with the next one when they are equal (and then
    #       skipping both); finally, fill up with empty cells to the length of the row.
    raise NotImplementedError("slide_row")   # remove this line when you are done


def slide(b: Board, direction: str) -> tuple[Board, int]:
    """The board after all its tiles slide in direction ("up", "down", "left" or "right"), and
    the points earned."""
    # TODO: with slide_row. A move to the left slides every row; to the right, every
    #       row reversed (reverse the result back). Up and down do the same with the columns,
    #       which are the rows of transpose(b) (transpose the result back).
    raise NotImplementedError("slide")   # remove this line when you are done


def player_moves(b: Board) -> list[str]:
    """The player's legal moves: the directions that change the board, in the order of
    DIRECTIONS."""
    # TODO: one line, with slide.
    raise NotImplementedError("player_moves")   # remove this line when you are done


def computer_moves(b: Board) -> list[Placement]:
    """The computer's possible placements: a 2 or a 4 in any empty cell. In the order of
    empty_cells, and in each cell the 2 before the 4."""
    # TODO: one line, with empty_cells.
    raise NotImplementedError("computer_moves")   # remove this line when you are done


# ------------------------------------------------------------------ part A: the game

@dataclass(frozen=True)
class State:
    """A position of adversarial 2048: the board, and whose turn it is."""
    board: Board
    player_to_move: bool = True

    def __str__(self) -> str:
        return show(self.board) + ("\n(the player to move)" if self.player_to_move else "\n(the computer to move)")


class Adversarial2048(Game[State, Action]):
    """Adversarial 2048 as a game: the player is MAX, and the computer is MIN. A terminal state
    is worth 1 if the player has won (a tile of the target value), -1 if it has lost (it is the
    player's turn and it cannot move)."""

    def __init__(self, target: int = 2048) -> None:
        self.target = target

    def max_to_move(self, state: State) -> bool:
        return state.player_to_move

    def actions(self, state: State) -> list[Action]:
        """The player's moves, or the computer's placements, depending on whose turn it is."""
        # TODO: with player_moves and computer_moves.
        raise NotImplementedError("actions")   # remove this line when you are done

    def result(self, state: State, action: Action) -> State:
        """The state after action: a move of the player slides the board (the points do not
        matter here); a placement of the computer puts its tile. Then it is the other side's
        turn."""
        # TODO: a move is a str; a placement is a tuple. Use slide and place.
        raise NotImplementedError("result")   # remove this line when you are done

    def is_terminal(self, state: State) -> bool:
        """True if the player has won (a tile of the target value), or if it is the player's turn
        and it cannot move."""
        # TODO: with max_tile and player_moves.
        raise NotImplementedError("is_terminal")   # remove this line when you are done

    def utility(self, state: State) -> float:
        """1 if the player has won, -1 if it has lost."""
        # TODO: one line.
        raise NotImplementedError("utility")   # remove this line when you are done
