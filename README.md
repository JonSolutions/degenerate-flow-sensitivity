# degenerate-flow-sensitivity

## Difficulty

Capacity planners and grid operators rely on sensitivity reports: what one
more unit of capacity on a lane is worth, what one unit less costs, and how
far a lane's cost can drift before the optimal cost stops changing linearly.
With integer data a network almost always has many optimal flows and many
optimal dual prices. The textbook report, built from the one optimal solution
a solver happens to return, is then wrong: it reports capacity values of
arcs that other optimal plans leave unsaturated, cost ranges of the wrong
width, and finite numbers where the true answer is "infeasible". The legacy
report in the task does exactly this. It is correct on the three public
examples, which have a unique optimum, and wrong on every hidden network.

A correct report has to reason about the whole set of optimal solutions.
Re-solving the network for every perturbation gives exact answers but is far
too slow at the stated sizes (up to 90 nodes and 490 arcs in 15 seconds).
The 45 hidden networks are synthetic and seeded: random degenerate networks,
tied-cost logistics networks with a hub, and chains of dense clusters joined by
fully used bridge arcs (where many true answers are null).

## Reference solution

`solution/report.py`. It solves once, then:

* flow ranges: the optimal flows are the feasible flows consistent with the
  optimal potentials' reduced costs, so an arc's range is its flow minus or
  plus a max-flow of re-routing through zero-reduced-cost residual arcs;
* one-sided rates (capacity raise/lower and query directions): the optimal
  value of a first-order min-cost flow for the change itself at the optimum
  (arcs inside their bounds move freely, arcs at a bound only away from it,
  capacity changes bind only on saturated arcs); infeasible means null;
* cost ranges: V is concave in one arc's cost with slope flow_min to the right
  and flow_max to the left; the breakpoints are the cheapest residual detours
  around the arc in optimal flows carrying flow_min or flow_max on it.

## Verification

`tests/test_hidden.py` collects only `/app/netsens/report.py`, runs it beside
pristine copies of the provided solver and CLI as an unprivileged user under a
15-second CPU limit, and compares every field exactly with sealed expected
reports in `tests/cases/`. Each expected report was confirmed at authoring time
by an independent implementation (`authoring/oracle.py`, its own
cycle-cancelling solver, for small, cluster and small logistics networks; the
exact re-solve baseline `authoring/brute_fast.py` for the larger networks).

## Layout

* `environment/app`: agent workspace (solver, CLI, legacy report, contract,
  examples, smoke tests).
* `solution/`: reference report and `solve.sh`.
* `tests/`: sealed verifier, pristine package copy, 45 cases, per-case CTRF.
* `authoring/`: generators, independent oracle, re-solve baseline, case
  builder, ablations and evidence. Not used at grading time.

Rebuild the hidden cases: `python3 authoring/build_cases.py` (aborts on any
disagreement between the reference and the independent checks).
