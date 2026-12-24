"""Planning (part C): computing exact values, when everything is known.

- solve computes the exact minimax value of a game, as a recursive search to the end of the
  game. The same state is reached along many paths; a table remembers the value of every state
  already solved, so that each is solved only once (memoization).
- For an MDP, value iteration computes the optimal values V*, and policy evaluation the values
  of a given policy, by dynamic programming with the Bellman equations of the lecture:

    Q(s, a) = sum over the outcomes (p, s', r) of a in s of  p * (r + gamma * V(s'))
    V*(s)   = max over the actions a of Q*(s, a)     and V(s) = 0 if s is terminal

  Both work IN PLACE: they keep a single table of values, and each update uses the values in
  the table at that moment, including those already updated in the same sweep. (Unlike the lab,
  where each sweep computed a new table from the previous one.) Updating in place also
  converges, and the order of the states can make it much faster: see the experiments.
"""
from core.game import A, Game, S
from core.mdp import MDP


def solve(game: Game[S, A], state: S, table: dict[S, float]) -> float:
    """The exact minimax value of state: the utility the players get if both play perfectly to
    the end of the game (no depth limit, no evaluation). The game must be finite.

    table holds the values of the states already solved: if state is in it, return its value;
    otherwise compute it (recursively, as minimax) and store it in the table before returning
    it."""
    # just copy the code of minimax, and add a table
    if state in table:
        return table[state]

    if game.is_terminal(state):
        value = game.utility(state)
        table[state] = value
        return value

    values = []
    for action in game.actions(state):
        next_state = game.result(state, action)
        child_value = solve(game, next_state, table)
        values.append(child_value)

    if game.max_to_move(state):
        value = max(values)
    else:
        value = min(values)

    table[state] = value
    return value


def q_value(mdp: MDP[S, A], values: dict[S, float], state: S, action: A, gamma: float) -> float:
    """Q(state, action) according to values: the sum, over the outcomes (p, s', r) of action in
    state, of p * (r + gamma * V(s')), where V(s') is values[s'], or 0 if s' is terminal."""
    # follow the formula directly
    total = 0
    for p, next_state, reward in mdp.transitions(state, action):
        if mdp.is_terminal(next_state):
            next_value = 0
        else:
            next_value = values[next_state]

        total += p * (reward + gamma * next_value)

    return total


def value_iteration(mdp: MDP[S, A], gamma: float = 1.0, tolerance: float = 1e-9,
                    max_sweeps: int = 100_000) -> tuple[dict[S, float], int]:
    """V*, by value iteration in place. Start with V(s) = 0 for every state. In each sweep, go
    through the states in the order of mdp.states(), and set the value of every state that is
    not terminal to the largest q_value of its actions (terminal states stay at 0). Stop after
    a sweep in which no value changed by more than tolerance, or after max_sweeps sweeps.
    Returns the values and the number of sweeps made."""
    sweep = 0
    values = {}

    for state in mdp.states():
        values[state] = 0.0

    while sweep < max_sweeps:
        sweep += 1
        stable = True

        for state in mdp.states():
            if mdp.is_terminal(state):
                continue

            old_value = values[state]
            q_values = []
            for action in mdp.actions(state):
                q = q_value(mdp, values, state, action, gamma)
                q_values.append(q)
            values[state] = max(q_values)

            if abs(values[state] - old_value) > tolerance:
                stable = False

        if stable:
            break

    return values, sweep


def greedy_policy(mdp: MDP[S, A], values: dict[S, float], gamma: float = 1.0) -> dict[S, A]:
    """The policy that is greedy with respect to values: for every state that is not terminal,
    the action with the largest q_value (if several, the first in the order of mdp.actions)."""
    policy = {}

    for state in mdp.states():
        if mdp.is_terminal(state):
            continue

        best_value = float("-inf")
        best_action = None

        for action in mdp.actions(state):
            q = q_value(mdp, values, state, action, gamma)
            if q > best_value:
                best_value = q
                best_action = action

        policy[state] = best_action

    return policy


def evaluate_policy(mdp: MDP[S, A], policy: dict[S, A], gamma: float = 1.0, tolerance: float = 1e-9,
                    max_sweeps: int = 100_000) -> tuple[dict[S, float], int]:
    """The values of policy (which gives an action for every state that is not terminal): for
    every state, the expected total reward from it when following the policy. By iterative policy
    evaluation, in place: like value_iteration, but each state takes the q_value of the action
    of the policy instead of the largest one. Returns the values and the number of sweeps."""
    # similar to value_iteration
    sweep = 0
    values = {}

    for state in mdp.states():
        values[state] = 0.0

    while sweep < max_sweeps:
        sweep += 1
        stable = True

        for state in mdp.states():
            if mdp.is_terminal(state):
                continue

            old_value = values[state]
            action = policy[state]
            values[state] = q_value(mdp, values, state, action, gamma)

            if abs(values[state] - old_value) > tolerance:
                stable = False

        if stable:
            break

    return values, sweep
