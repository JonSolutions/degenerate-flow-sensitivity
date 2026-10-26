"""Capacity-planning sensitivity report for a min-cost flow network.

The report is read by planners deciding where extra lane capacity is worth
buying and how far a lane's cost can drift before the plan changes.  It is
derived from the optimal flow and the optimal node potentials returned by
``flow.min_cost_flow``:

* the reduced cost of an arc, ``cost + potential[tail] - potential[head]``, is
  the marginal value of its capacity when the arc is saturated;
* a unit of extra supply at node v changes the optimal cost by
  ``-potential[v]``;
* an arc's cost can move up until re-routing its flow around it becomes
  cheaper (cheapest residual path around the arc), and down until pushing more
  flow through it pays (cheapest residual path back around it).
"""
from .flow import min_cost_flow


def _cheapest_path(n, arcs, flow, skip, src, dst):
    dist = [None] * n
    dist[src] = 0
    for _ in range(n):
        changed = False
        for k, (t, h, u, c) in enumerate(arcs):
            if k == skip:
                continue
            if flow[k] < u and dist[t] is not None and (dist[h] is None or dist[t] + c < dist[h]):
                dist[h] = dist[t] + c
                changed = True
            if flow[k] > 0 and dist[h] is not None and (dist[t] is None or dist[h] - c < dist[t]):
                dist[t] = dist[h] - c
                changed = True
        if not changed:
            break
    return dist[dst]


def report(problem):
    n = problem["nodes"]
    supply = problem["supply"]
    arcs = [(a["tail"], a["head"], a["capacity"], a["cost"]) for a in problem["arcs"]]
    solved = min_cost_flow(n, [(t, h, 0, u, c) for t, h, u, c in arcs], supply)
    if solved is None:
        raise ValueError("infeasible network")
    total, flow, potential = solved
    reduced = [c + potential[t] - potential[h] for t, h, u, c in arcs]

    out_arcs = []
    for k, (t, h, u, c) in enumerate(arcs):
        saturated = flow[k] == u
        raise_rate = reduced[k] if saturated else 0
        if u == 0:
            lower_rate = None
        else:
            lower_rate = -reduced[k] if saturated else 0
        if flow[k] == 0:
            high = None
        else:
            high = _cheapest_path(n, arcs, flow, k, t, h)
        if saturated:
            low = None
        else:
            back = _cheapest_path(n, arcs, flow, k, h, t)
            low = None if back is None else -back
        out_arcs.append({"id": problem["arcs"][k]["id"], "flow_min": flow[k], "flow_max": flow[k],
                         "raise": raise_rate, "lower": lower_rate,
                         "cost_low": low, "cost_high": high})

    out_queries = []
    for q in problem.get("queries", []):
        d_supply = [0] * n
        for v, dv in q.get("supply", []):
            d_supply[v] += dv
        if sum(d_supply) != 0:
            out_queries.append({"id": q["id"], "rate": None})
            continue
        rate = -sum(potential[v] * d_supply[v] for v in range(n))
        for k, dv in q.get("capacity", []):
            if flow[k] == arcs[k][2]:
                rate += reduced[k] * dv
        out_queries.append({"id": q["id"], "rate": rate})
    return {"cost": total, "arcs": out_arcs, "queries": out_queries}
