# Assignment 2: report

## Team

**Team number:**

| Name | Student ID | Main contributions |
|---|---|---|
| | | |
| | | |
| | | |

## Part A: the game

### A1 · Moves

`slide_row` copies the nonzero tiles into `tiles` in their original order. We scan
from left to right. If two neighbours match, we merge them, add their sum to the
score and advance by two. Otherwise, we copy one tile and advance by one. We write
to a separate list so a new tile cannot merge again, then pad it with zeros to
`len(row)`. For example, sliding `2 . 2 4` left gives `4 4 . .` and earns 4 points.

`slide` reuses this rule in all four directions. We transpose the board for up and
down (`vertical`) and reverse each row for right and down (`reverse`). A downward
move uses both steps, so `slide_row` reads each column from bottom to top. We sum
the points and undo the transformations to restore the board's orientation.

### A2 · The game

A state records the board and whose turn it is. `actions` uses `player_to_move` to
select the legal moves. For MAX, `player_moves` keeps every direction that changes
the board, even if it earns no points. For MIN, `computer_moves` lists two choices
per empty cell, placing a 2 or a 4. `result` applies `slide` or `place` and switches
turns without storing the score.

`is_terminal` detects a win as soon as a tile reaches the target. For example,
merging two 8s to reach a target of 16 earns 16 points and ends the game before
MIN can place a tile. If MAX starts a turn below the target with no legal slide,
MAX loses. For terminal states, `utility` returns +1 for a win and −1 for a loss.

**Part A tests.** All 15 tests passed with `python -m unittest tests.test_game`.

### A3 · Proofs

**(a) A legal slide leaves at least one empty cell.**

Let's look at when a player start to slide.

Case 1: It has empty cells. We know a slide from player will never add more tiles, so after slides,
either the same number of tiles or less. So after the slide, there are still empty cells.

Case 2: It was full, but the player have no more legal actions. Then game ends immediately,
and the player fails so the player cannot slide anymore.

Case 3: It was full, but the player have some legal actions. This means there are some tiles nearby
that can be combined so after sliding, they combine and the board will not be full,
which means there leaves one empty cell at least.

**(b) Every game ends.**

Let $S$ be the sum of all tiles, $N$ the number of cells and $T$
the target. Sliding preserves $S$, since merging two copies of $x$ replaces them by $2x$.
Every computer placement increases $S$ by at least 2. An infinite play would contain
infinitely many placements by alternation and (a), so $S$ would be unbounded. Yet before a
win every tile is smaller than $T$, so $S < NT$. This contradiction rules out infinite play.

## Part B: adversarial search

Briefly describe your implementation of alpha-beta and of the ordering. Do all the tests of
part B pass?

**Your evaluation function.** Define it, and explain your choices.

### Experiments

Paste here the tables printed by `python experiments.py --team N --part search`.

```

```

Paste here the table printed by `python experiments.py --team N --part games`.

```

```

### Questions 1 to 4

## Part C: planning

Paste here the tables printed by `python experiments.py --team N --part solve` and
`--part planning`.

```

```

### Questions 5 to 7

## Part D: Q-learning

Paste here the tables printed by `python experiments.py --team N --part learning`.

```

```

### Question 8

## Use of AI tools

For part A, the code, OpenAI Codex read the assignment and lecture slides with me together. I implemented all the code on my own and I tested them by hand. After that I let codex to recheck and that is. For the proof part of A, I wrote them completely myself.
