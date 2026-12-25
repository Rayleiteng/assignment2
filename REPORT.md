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

**1. Alpha-beta.** At depth 1, both searches generated 16 states. From depth 2 to 5,
alpha-beta’s savings grew from 53% to 88% with empty cells and from 33%
to 82% with our evaluation. Deeper searches let each cutoff skip more states.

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

On position 2 at depth 2, all four slides leave five empty cells, so sorting
by empty cells keeps the original order. Our evaluation puts left first.
Searching it first lets us prune earlier, cutting the count from 30 to 18 states.

**3. Evaluation and depth.** Both `2 2 . .` and `2 4 . .` have two empty
cells. Only the first offers a merge. Rewarding these chances alongside space
and tile layout gave higher mean scores in all nine comparisons.

Against the random computer, depth 3 won 4 out of 10 games with our evaluation,
compared with 2 at depth 1. It took 47.3 seconds instead of 3.3. We would choose
depth 1 for speed and depth 3 for a better chance of reaching 2048.

**4. Opponents.** The depth-2 alpha-beta computer held us to the lowest
average score in all six settings. It considers our best reply to each
placement. The nasty computer tries to restrict our legal moves only 45% of
the time. On position 2 at depth 3, minimax chose up. Using the random
computer’s actual placement probabilities, left had the highest expected score.
Minimax fits the depth-2 alpha-beta computer better because it considers the
player’s best reply before placing a tile.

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


Value iteration, with the states in two orders. The win probability is the expected value
of the start boards, with the optimal policy.

board  target   states  order      sweeps     time      win
2x2        16      254  forward        10    0.00s   0.8282
2x2        16      254  backward        2    0.00s   0.8282
2x3        64   29,322  forward        40    3.06s   0.6964
2x3        64   29,322  backward        2    0.19s   0.6964

The optimal win probability against computers more or less nasty (2x3, to 64):

     p     0.00      0.25      0.45*     0.50      0.75      1.00    (* yours)
   win   0.9393    0.8036    0.6964    0.6715    0.5706    0.4862

Policies against your team's computer (2x3, to 64): their exact win probabilities.

optimal (value iteration)                      0.6964
first legal move (up, down, left, right)       0.0003  (0.1s)
alpha-beta 1, empty cells                      0.0008  (0.6s)
alpha-beta 2, empty cells                      0.0890  (2.8s)
alpha-beta 1, yours                            0.1729  (0.9s)
alpha-beta 2, yours                            0.2282  (4.3s)

A computer that is always nasty (p = 1), on 2x3 to 32:
the optimal policy wins with probability 0.9988
### Questions 5 to 7
**5. By the result of the experiments, we can directly get that the largest tile that plyaer force on 2x2 and 2x3 are 8 and 16. The reason why 'solve' needs fewer states than minimax and alpha-beta is that it will avoid generating the children of the states that we have obtained.In my code, the recursion will send the child_value to values.Therefore, if I find one state has already in my table,I don't need to explore its children because I can return its value from my table. Theoretically, we can also use solve on a 4×4 board because the game is finite. However, the number of possible states grows exponentially with the number of cells. Although memoization avoids repeated calculations, we still need to compute and store each distinct reachable state. Therefore, solving the original 4×4 game with a target of 2048 would require too much time and memory to be practical.
**6.The order of states matters because the value of the current state depends on the values of its successors. Since the values are updated in place, the newly updated values can be used immediately. Therefore, if we update the successors before the current state, we can use more accurate values and reduce the number of sweeps needed for convergence.

Let M(s) be the sum of all tiles on the board. Moving and merging tiles do not change the sum. After each move, the computer adds a tile of value 2 or 4 unless the player has already won. Therefore, every non-terminal successor has a larger sum than the current state.
We can prove the result by induction on the sum of tiles in decreasing order.For the non-terminal states with the largest sum, all successors are terminal, so their optimal values can be calculated directly.Assume that all states with a sum greater than \(k\) already have their correct optimal values. For a state with a sum of \(k\), all its non-terminal successors have larger sums and have already been correctly updated. Therefore, according to the Bellman equation, its optimal value can also be calculated correctly.Thus, the first sweep computes the exact optimal values of all states. The second sweep finds no changes and the algorithm stops.

The lab version creates a new table in each sweep and only uses values from the previous table. Therefore, the order of states does not matter, and information can only propagate one step per sweep. Using the lab's Q-value update and stopping condition, it requires 10 sweeps for the 2×2 board and 43 sweeps for the 2×3 board.

According to the experimental results, the optimal win probability decreases as the computer becomes nastier. This is because a nasty computer tries to leave the player with fewer legal moves. When \(p\) increases from 0 to 1, the win probability decreases from 0.9393 to 0.4862. For our team, p=0.45, and the win probability is 0.6964.

**7
Alpha-beta assumes that the computer always makes the worst move for the player, while our computer only behaves nastily with probability 0.45. Therefore, alpha-beta may be too conservative. Moreover, alpha-beta has a limited search depth and uses an evaluation function to estimate the value of states. Value iteration considers the actual transition probabilities and computes the optimal long-term win probability.
Alpha-beta would be a better choice against a perfect adversarial computer because it assumes that the opponent always chooses the worst possible move for the player.
The always-nasty computer only tries to minimize the number of legal moves available to the player in the next state. It does not consider the long-term consequences of its decisions. However, a perfect computer considers the entire game and chooses moves that minimize the player's final utility. Therefore, even when p = 1, the nasty computer can still make poor decisions that the optimal policy can exploit. This explains why the player can reach 32 with a probability of 0.9988.
## Part D: Q-learning

Paste here the tables printed by `python experiments.py --team N --part learning`.

== Part D: Q-learning against your team's computer (p = 0.45) ==

alpha = 0.2, epsilon = 0.1, gamma = 1. After every 10% of the episodes:
- greedy: the exact win probability of the greedy policy of the Q-table (by policy evaluation);
- while learning: the fraction of the episodes won while learning, since the previous line;
- visited: the number of states in the Q-table.

2x2 to 16, initial Q-values 0 (the optimal policy wins with probability 0.8282; 196 states are not terminal)

  episodes    greedy  while learning   visited
     2,000    0.6065           0.477       169
     4,000    0.7808           0.646       179
     6,000    0.8029           0.683       181
     8,000    0.8131           0.715       184
    10,000    0.8278           0.708       184
    12,000    0.8244           0.704       184
    14,000    0.8226           0.707       185
    16,000    0.8161           0.710       187
    18,000    0.8278           0.703       187
    20,000    0.8251           0.707       187
(0s)

2x2 to 16, initial Q-values 1 (the optimal policy wins with probability 0.8282; 196 states are not terminal)

  episodes    greedy  while learning   visited
     2,000    0.7929           0.641       177
     4,000    0.8222           0.705       188
     6,000    0.8140           0.719       190
     8,000    0.8263           0.708       191
    10,000    0.8234           0.695       192
    12,000    0.8100           0.692       193
    14,000    0.8279           0.695       193
    16,000    0.8251           0.718       193
    18,000    0.8249           0.690       193
    20,000    0.8240           0.714       193
(0s)

2x3 to 64, initial Q-values 0 (the optimal policy wins with probability 0.6964; 24,282 states are not terminal)

  episodes    greedy  while learning   visited
    20,000    0.0003           0.000     8,427
    40,000    0.0003           0.000     9,782
    60,000    0.0003           0.000    10,582
    80,000    0.0003           0.000    11,161
   100,000    0.0003           0.000    11,523
   120,000    0.0003           0.000    11,818
   140,000    0.0003           0.000    12,078
   160,000    0.0003           0.000    12,308
   180,000    0.0003           0.000    12,510
   200,000    0.0003           0.000    12,711
(14s)

2x3 to 64, initial Q-values 1 (the optimal policy wins with probability 0.6964; 24,282 states are not terminal)

  episodes    greedy  while learning   visited
    20,000    0.1354           0.031    13,810
    40,000    0.2541           0.111    15,748
    60,000    0.3363           0.154    16,736
    80,000    0.3685           0.181    17,420
   100,000    0.4657           0.214    17,878
   120,000    0.5083           0.247    18,192
   140,000    0.5600           0.271    18,431
   160,000    0.5942           0.292    18,631
   180,000    0.6114           0.289    18,806
   200,000    0.6197           0.303    18,920
(27s)
### Question 8
On the 2×2 board, both initial Q-values lead to similar results after 20,000 episodes. The greedy policy achieves a win probability of 0.8251 with initial Q-values of 0 and 0.8240 with initial Q-values of 1. Both are close to the optimal probability of 0.8282. However, initial Q-values of 1 lead to faster learning at the beginning.On the 2×3 board, the difference is much larger. After 200,000 episodes, the greedy policy achieves a win probability of only 0.0003 with initial Q-values of 0, compared with 0.6197 with initial Q-values of 1.

Since the agent only receives a reward of 1 when it reaches the target and 0 otherwise, it is difficult to learn with initial Q-values of 0. Losing a game does not change a zero Q-value, and reaching 64 by chance is very difficult.With initial Q-values of 1, actions that lead to failure gradually receive lower Q-values. Unexplored actions keep their initial value of 1, which encourages the agent to explore other actions and learn from failures.

During learning, the agent follows an epsilon-greedy policy with epsilon equal to 0.1. It sometimes chooses random actions for exploration, which may lead to unnecessary losses. The greedy policy always chooses an action with the highest Q-value. Therefore, it achieves a higher win probability in our experiments.
On the 2×2 board, the agent visited 187 out of 196 non-terminal states with initial Q-values of 0 and 193 with initial Q-values of 1. On the 2×3 board, it visited 12,711 out of 24,282 non-terminal states with initial Q-values of 0 and 18,920 with initial Q-values of 1. These results also show that optimistic initialization encourages exploration.
## Use of AI tools

For part A, the code, OpenAI Codex read the assignment and lecture slides with me together. I implemented all the code on my own and I tested them by hand. After that I let codex to recheck and that is. For the proof part of A, I wrote them completely myself.

For Part B, I wrote the code myself and discussed generators, pruning and
feature weights with OpenAI Codex. I used it to review my code and run tests,
then fixed the bugs we found. It also helped me run the experiments and
draft this part of the report.
For partC and partB, chatgpt help analyze and generate the report.
