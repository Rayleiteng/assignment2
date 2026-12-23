# Assignment 2: report

## Team

**Team number:** 4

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

### Search and tests

We count one level per slide or placement. We use utility for terminal states
and evaluate other leaves at the depth limit. MAX raises $\alpha$ and cuts off
when its best value reaches $\beta$ or higher. MIN lowers $\beta$ and cuts off
at $\alpha$ or lower. We update the bounds at the root too.

With ordering on, we sort by `leaf_value`, highest first for MAX and lowest
first for MIN, preserving ties. At depth 1 we skip sorting to avoid evaluating
leaves we could prune.

All 17 tests passed with `python -m unittest tests.test_adversarial`.

### Our evaluation function

We want room to move, chances to merge and large tiles lined up near a corner.

$$
V = 0.99 \cdot \frac{16f_1 + 24f_2 + f_3 + 20f_4}{61}.
$$

- $f_1$ is the fraction of empty cells.
- For $f_2$, we remove gaps and count non-overlapping equal neighbours in
  each row and column separately. We divide by $r(c-1)+c(r-1)$ for $r$ rows
  and $c$ columns, using 0 if the denominator is zero.
- $f_3$ is 1 if any corner holds the largest nonzero value and 0 otherwise.
- For $f_4$, we sum all increases and all decreases in magnitude across the
  rows from left to right, including zeros. We take the smaller total and
  repeat for columns from top to bottom. If these penalties sum to $D$ and
  the tiles sum to $S$, then $f_4=1-D/(2S)$, or 1 if $S=0$.

A $4 \times 4$ board has 16 cells and 24 adjacent pairs. This is why we gave
one empty cell, one possible merge and the corner bonus equal weight. Each is
worth as much as a 0.05 rise in $f_4$. Since each feature lies in $[0,1]$,
$0 \leq V \leq 0.99$.

### Experiments

`python experiments.py --team 4 --part search`

```text
== Part B: minimax and alpha-beta on your team's positions (4x4, to 2048) ==

position 1         position 2         position 3         position 4
 64   4   .   .      8   2   2   .      2   .   .   2    64 32 16  .
128   8   .   .     16   4   .   .      .   4   8   4     2 16  4  .
 64   .   .   .     64  32   2   .      .   .  16  16     8  2  .  .
 32   2   .   2    128  64   8   4      8  32  64 128     .  .  .  2

States generated (in total, for the four positions), and time. 'Agree': the three searches
return the same values, and minimax and alpha-beta the same moves.

evaluation: empty cells
depth             minimax          alpha-beta             ordered  agree
    1          16   0.00s          16   0.00s          16   0.00s  yes
    2         228   0.02s         108   0.01s          84   0.01s  yes
    3         977   0.04s         394   0.01s         387   0.02s  yes
    4      10,699   0.83s       2,375   0.18s       1,710   0.12s  yes
    5      44,860   1.83s       5,536   0.30s       4,975   0.31s  yes
    6                   -      32,030   3.18s      28,160   2.70s  yes

evaluation: yours
depth             minimax          alpha-beta             ordered  agree
    1          16   0.00s          16   0.00s          16   0.00s  yes
    2         228   0.02s         152   0.02s          98   0.01s  yes
    3         977   0.06s         439   0.03s         421   0.04s  yes
    4      10,699   1.25s       2,845   0.33s       1,894   0.32s  yes
    5      44,860   3.39s       7,988   0.54s       5,155   0.45s  yes
    6                   -      49,683   6.17s      28,515   3.30s  yes
```

`python experiments.py --team 4 --part games`

```text
== Part B: games on 4x4 boards, to 2048 ==

Each line: 10 games, from the same 10 start boards. The largest tile of each game
(from the best game to the worst), and the averages of the score and of the number of moves.

player                    computer              largest tiles                                         score  moves    time
alpha-beta 1, empty cells random                512 512 256 256 256 256 128 128 128 128                3256    268    0.6s
alpha-beta 1, empty cells nasty, p = 0.45       256 256 256 256 256 128 128 128 64 64                  2170    179    1.3s
alpha-beta 1, empty cells alpha-beta 2, yours   32 32 32 32 32 32 32 32 16 16                           247     41    1.4s
alpha-beta 2, empty cells random                1024 1024 512 512 512 512 512 512 256 128              6984    469    8.4s
alpha-beta 2, empty cells nasty, p = 0.45       256 256 256 256 256 256 256 256 128 128                2771    213    5.5s
alpha-beta 2, empty cells alpha-beta 2, yours   128 128 128 64 64 64 32 32 32 32                        607     64    2.3s
alpha-beta 3, empty cells random                512 512 512 512 512 512 512 512 256 256                5846    409   12.8s
alpha-beta 3, empty cells nasty, p = 0.45       512 512 512 512 512 512 512 256 256 256                5078    322   10.1s
alpha-beta 3, empty cells alpha-beta 2, yours   128 128 128 128 128 128 128 64 64 64                   1025     92    4.6s
alpha-beta 1, yours       random                2048 2048 1024 1024 1024 1024 1024 1024 512 512       14839    845    3.3s
alpha-beta 1, yours       nasty, p = 0.45       1024 1024 1024 1024 512 512 256 256 256 256            7554    436    4.3s
alpha-beta 1, yours       alpha-beta 2, yours   256 256 256 256 256 128 128 128 128 64                 1894    131    2.7s
alpha-beta 2, yours       random                2048 2048 2048 1024 1024 1024 1024 1024 512 512       15275    846   27.9s
alpha-beta 2, yours       nasty, p = 0.45       1024 1024 512 512 512 512 512 512 512 256              8050    474   17.1s
alpha-beta 2, yours       alpha-beta 2, yours   128 128 128 128 128 128 128 128 64 64                  1366    109    4.2s
alpha-beta 3, yours       random                2048 2048 2048 2048 1024 1024 1024 1024 1024 512      16281    884   47.3s
alpha-beta 3, yours       nasty, p = 0.45       1024 1024 1024 1024 1024 512 512 512 512 256          10151    566   37.0s
alpha-beta 3, yours       alpha-beta 2, yours   512 512 512 512 512 256 256 256 256 256                3891    218   17.7s
```

### Questions 1 to 4

**1. Alpha-beta.** Both searches generated 16 states at depth 1. Savings grew
with depth because a cutoff could skip a larger subtree. At depth 5, the last
depth tested for minimax, the count fell from 44,860 to 5,536 with empty
cells (88% fewer) and to 7,988 with our evaluation (82% fewer).

Pruning cannot change the root value. For example, on the lecture tree MAX
can already get 3 when MIN finds a 2 in the next branch. Checking more leaves
can only keep or lower that minimum. Both searches keep the first best move,
so they agree on ties unless we change the order.

**2. Ordering.** Trying promising moves first led to earlier cutoffs. We saved
states at depths 2 to 6 with both evaluations. At depth 6 we saved 12% with
empty cells and 43% with ours. Slides can free different numbers of cells,
but every placement fills one. The baseline therefore gives all nonterminal
placements after a slide the same value. Our features can tell them apart.
Sorting still requires generating and scoring every child. At depth 3 with
our evaluation, we generated fewer states (421 vs 439) but took slightly
longer (0.04 vs 0.03 s).

**3. Evaluation and depth.** Both `2 2 . .` and `2 4 . .` have two empty
cells. Only the first offers a merge. Rewarding these chances alongside space
and tile layout gave higher mean scores in all nine comparisons.

Against random play, we would pick depth 1 for speed. It already outscored
the depth-3 baseline (14,839 vs 5,846). Depth 3 helped us reach 2048 more
often (4 wins in 10 games vs 2), but took 47.3 s instead of 3.3 s in total.
Against alpha-beta, our average fell from 1,894 to 1,366 at depth 2, where
we see the placement. At depth 3 we also see our reply and averaged 3,891.

**4. Opponents.** The depth-2 alpha-beta computer held us to the lowest
average score in all six settings. It considers our best reply to each
placement. The nasty computer tries to restrict our legal moves only 45% of
the time. Minimax fits the alpha-beta opponent fairly well despite its limited
depth. It is too cautious against random play because it assumes the worst
placement even when that outcome is unlikely.

### Checks and fixes

- Our first `minimax_decision` always maximised. We added the MIN case.
- On the lecture tree, switching from a list to a generator in the recursive
  search avoided generating two pruned leaves (12 states down to 10).
- We stopped counting `2 2 2` twice by skipping both tiles after a match.
- Choosing a direction per row and column gave every $2 \times 2$ board a
  perfect $f_4$. We now choose one direction per axis. Scores stayed in range
  on all 8,964 small boards we checked using $\{0,2,4,8\}$.

## Part C: planning

Paste here the tables printed by `python experiments.py --team N --part solve` and
`--part planning`.

board  target  value     table  generated    time              minimax           alpha-beta
2x2         8     +1       131        272   0.00s        4,653   0.03s          418   0.00s
2x2        16     -1       375        824   0.00s            > 200,000        7,398   0.06s
2x2        32     -1       731      1,520   0.01s            > 200,000       17,276   0.17s
2x3         8     +1     1,096      3,043   0.02s            > 200,000       14,580   0.14s
2x3        16     +1     5,976     16,515   0.10s            > 200,000            > 200,000
2x3        32     -1    19,596     51,465   0.31s            > 200,000            > 200,000
2x3        64     -1    46,388    115,739   0.74s            > 200,000            > 200,000

The largest tile the player can force: 2x2: 8; 2x3: 16

### Questions 5 to 7

## Part D: Q-learning

Paste here the tables printed by `python experiments.py --team N --part learning`.

```

```

### Question 8

## Use of AI tools

For part A, the code, OpenAI Codex read the assignment and lecture slides with me together. I implemented all the code on my own and I tested them by hand. After that I let codex to recheck and that is. For the proof part of A, I wrote them completely myself.

For Part B, I wrote the code myself and discussed generators, pruning and
feature weights with OpenAI Codex. I used it to review my code and run tests,
then fixed the bugs we found. It also helped me run the experiments and
draft this part of the report.
