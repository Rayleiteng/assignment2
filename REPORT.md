# Assignment 2: report

## Team

**Team number:** 4

|名字| Student ID | Main contributions |
|---|---|---|
| Teng LEI | 999019730 | All code for Parts A and B and the Part A report |
| Taoyang ZUO | 999020290 | report of part C D|
| Ziyi GU | 999019607 | Part B report and answers to Questions 1-4 |
| Boyi ZHANG | 999020225 | | Part D code and report|
| Hansheng XIAO | 999020076 | part C code|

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

MAX raises $\alpha$, MIN lowers $\beta$, and we prune when $\alpha \geq \beta$.
We sort by `leaf_value` from highest to lowest for MAX and lowest to highest
for MIN. At depth 1, sorting would evaluate leaves we could skip.
All 17 tests passed.

### Our evaluation function

`2 2 . .` and `2 4 . .` look equally good if we only count empty cells.
We prefer the first row because we can merge the two 2s.

$$
V = 0.99 \cdot \frac{16f_1 + 24f_2 + f_3 + 20f_4}{61}.
$$

- $f_1$ is the fraction of empty cells.
- $f_2$ is the number of possible merges divided by the number of adjacent
  cell pairs (0 if none). We ignore gaps and use each tile at most once per axis.
- $f_3$ is 1 if a corner holds the largest tile and 0 otherwise.
- $f_4$ rewards rows and columns that follow a consistent direction.
  Across all rows, we take the smaller of the total rise and fall, including
  zeros. We repeat this for columns. With combined penalty $D$ and tile sum
  $S$, we use $f_4=1-D/(2S)$, or 1 on an empty board.

On a $4\times4$ board, an empty cell, a merge, the corner bonus and a 0.05
increase in $f_4$ all carry equal weight. Scaling by 0.99 keeps a win worth more.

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
Pruned branches can't improve the root value. Without ordering, both searches
break ties by taking the first best move.

**2. Ordering.** Both evaluations saved states at depths 2 to 6. At depth 6,
ordering saved 43% with ours but only 12% with empty cells. Every placement
fills one cell, so the baseline can't distinguish nonterminal placements.
Sorting can still slow us down since we score every child upfront.

On position 2 at depth 2, all four slides leave five empty cells, so sorting
by empty cells keeps the original order. Our evaluation puts left first.
Searching it first lets us prune earlier, cutting the count from 30 to 18 states.

**3. Evaluation and depth.** Our evaluation gave higher average scores in
all nine comparisons. Against the random computer, depth 3 won 4 out of 10 games with our evaluation,
compared with 2 at depth 1. It took 47.3 seconds instead of 3.3. We would choose
depth 1 for speed and depth 3 for a better chance of reaching 2048.
Against alpha-beta, seeing our reply at depth 3 was worth it. Our average
score rose from 1,366 at depth 2 to 3,891.

**4. Opponents.** The depth-2 alpha-beta computer was hardest in all six
settings. Against random play, assuming the worst placement can make us too
cautious because that placement may be rare. On position 2 at depth 3, minimax chose up. Using the random
computer’s actual placement probabilities, left had the highest expected score.
Minimax fits the depth-2 alpha-beta computer better because it considers the
player’s best reply before placing a tile.

## Part C: planning

### Experiments

`python experiments.py --team 4 --part solve`

```text
== Part C: solving small boards exactly ==

2x2      2x3      
. 2      . . .    
. 2      2 . 2    

The value of the start board (the player to move) with perfect play, for each target. Solve:
the states in the table, and the states generated. Minimax and alpha-beta without a depth
limit (and without a table): the states generated, up to 200,000.

board  target  value     table  generated    time              minimax           alpha-beta
2x2         8     +1       131        272   0.00s        4,653   0.03s          418   0.00s
2x2        16     -1       375        824   0.00s            > 200,000        7,398   0.06s
2x2        32     -1       731      1,520   0.01s            > 200,000       17,276   0.17s
2x3         8     +1     1,096      3,043   0.02s            > 200,000       14,580   0.14s
2x3        16     +1     5,976     16,515   0.10s            > 200,000            > 200,000
2x3        32     -1    19,596     51,465   0.31s            > 200,000            > 200,000
2x3        64     -1    46,388    115,739   0.74s            > 200,000            > 200,000

The largest tile the player can force: 2x2: 8; 2x3: 16
```

`python experiments.py --team 4 --part planning`

```text
== Part C: planning against your team's computer (nasty with probability p = 0.45) ==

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
```

### Questions 5 to 7

**5. Solving.** From the start boards shown above, the largest tiles the player
can force are 8 on the 2×2 board and 16 on the 2×3 board. The next targets,
16 and 32 respectively, both have minimax value −1.

Different move sequences can reach the same board with the same player to
move. When `solve` encounters that state again, it returns the stored value
without expanding its children. This explains why the 2×2 search for 8
generated 272 successors but stored only 131 distinct states. Plain minimax
generated 4,653 successors. Alpha-beta pruned some branches but still
generated 418 because it did not cache solved states.

The 4×4 game with target 2048 is finite, so the same algorithm applies in
principle. In practice, even storing and solving each distinct reachable
state once would take too much memory and time.

**6. Value iteration.** An in-place update immediately changes the value
available to later states in the same sweep. If we process a state before
its successors, we may have to wait until the next sweep to use their new
values. In our experiments, forward order took 10 sweeps on 2×2 and 40 on
2×3. Backward order took two on each board and gave the same win probabilities.

To prove why, let $M(s)$ be the sum of the tiles on board $s$. Sliding and
merging preserve this sum. If the slide reaches the target, the game ends
with reward 1. Otherwise, the computer adds a 2 or a 4. Hence every
non-terminal successor $s'$ satisfies $M(s') > M(s)$.

We use induction in decreasing order of $M(s)$. A non-terminal board with
the largest sum can only have terminal successors. We know the immediate
rewards, and terminal states have zero future value. The first update
therefore gives the exact optimal value for each such board.

Assume that all boards with sums greater than $k$ already have their exact
optimal values. For a board with sum $k$, every non-terminal successor has
already been updated. Thus each action's expected return uses exact successor
values. Taking the maximum gives the exact optimal value of the current
board. By induction, the first backward sweep solves all states. The second
sweep changes no values, so the algorithm stops.

The lab builds a new Q-table using only the previous sweep's entries.
Information travels back at most one move per sweep, regardless of the
order. Starting from zero with $\gamma=1$, the lab stops when the largest
absolute change across all state-action pairs is at most $10^{-9}$.
With this rule, it took 10 sweeps on 2×2 and 43 on 2×3.

For the 2×3 board with target 64, the optimal win probability fell at every
tested increase in $p$, from 0.9393 at $p=0$ to 0.4862 at $p=1$. At our
team's setting of $p=0.45$, it was 0.6964. A higher $p$ makes the computer
more likely to choose a placement that leaves the fewest legal moves.

**7. Planning against search.** On the 2×3 board with target 64, our best
tested alpha-beta player won with probability 0.2282, compared with 0.6964
for the optimal policy. Alpha-beta plans for the worst placement, even if
it is unlikely. At depths 1 and 2 it also relies on an estimate of the
remaining game. Value iteration uses the actual placement probabilities
and accounts for the entire game.

Alpha-beta is better suited to an adversarial computer that deliberately
minimises our final outcome. A depth limit can still make it miss a threat.

In C1, a perfect opponent can prevent us from reaching 32 from the specified
2×3 starting board. Even at $p=1$, the nasty computer only minimises our
number of legal moves on the next turn. It may leave us one winning move
when another placement would leave us several losing moves. This explains
how the optimal policy can win with probability 0.9988 against that rule.
The MDP also averages over random starting boards, while C1 uses a fixed start.

## Part D: Q-learning

### Experiments

`python experiments.py --team 4 --part learning`

```text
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
```

### Question 8

**8. Q-learning.** On 2×2, starting at 1 helped early in training. After
2,000 episodes, the greedy policy won with probability 0.7929, compared
with 0.6065 when starting at 0. After 20,000 episodes, both were close to
the optimum of 0.8282. The final probabilities were 0.8240 and 0.8251,
respectively.

On 2×3, starting at 0 left the greedy win probability at 0.0003 throughout
the recorded checkpoints. Starting at 1 raised it to 0.6197 after 200,000
episodes, compared with the optimum of 0.6964.

Only reaching the target earns a reward of 1. With zero initial values,
a loss leaves a zero estimate unchanged. Wins are so rare on 2×3 that
the agent seldom revisits the moves needed to carry a positive estimate
back to the starting boards. With initial values of 1, a move that ends
in a loss on its first try drops from 1 to 0.8 because the learning rate
is 0.2. Untried moves still have value 1, so the agent has a reason to
try them. This is optimistic initialisation.

During training, the agent chooses a random legal action with probability
0.1 at each step. One exploratory move can spoil a game. The training
column measures games played with a changing Q-table over the last batch.
The greedy column evaluates the fixed table at the end of that batch
without random exploration. For example, on 2×3 with initial values of 1,
the final batch won 30.3% of its games, while the greedy policy won with
probability 61.97%.

The table counts distinct non-terminal states where the agent updated at
least one action value.

| Board | Target | Initial Q = 0 | Initial Q = 1 | Total non-terminal states |
|---|---:|---:|---:|---:|
| 2×2 | 16 | 187 | 193 | 196 |
| 2×3 | 64 | 12,711 | 18,920 | 24,282 |

## Use of AI tools

For part A, the code, OpenAI Codex read the assignment and lecture slides with me together. I implemented all the code on my own and I tested them by hand. After that I let codex to recheck and that is. For the proof part of A, I wrote them completely myself.

For Part B, I wrote the code myself and discussed generators, pruning and
feature weights with OpenAI Codex. I used it to review my code and run tests,
then fixed the bugs we found. It also helped me run the experiments and
draft this part of the report.
For Parts C and D, we used ChatGPT and Codex to explain the algorithms,
suggest and review code, debug indentation, run tests and experiments,
check the lab's stopping rule, and help draft and format the report.
