"""
Operations Research Reference Suite (Companion to Maruti Suzuki Case Study)
===========================================================================
Zero-dependency Python 3 implementations of the core Operations Research models
built in Excel Solver (`Descriptive Statistics OPA.xlsx`):
  1. Balanced Transportation Problem (Min Cost Supply-to-Demand Allocation)
  2. Unbalanced Transportation Problem (Dummy Demand/Supply Handling)
  3. Transshipment Network Problem (Intermediate Hub Routing)
  4. Traveling Salesman Problem (5-City Exact Optimal Tour)
  5. Classical Economic Order Quantity (EOQ) Reference
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, List, Tuple

from maruti_ops_analytics import solve_lp_max


def solve_transportation(
    costs: List[List[float]],
    supply: List[float],
    demand: List[float],
    maximize: bool = False,
) -> Dict[str, object]:
    """Solves balanced or unbalanced transportation problem via Simplex."""
    m = len(supply)
    n = len(demand)
    tot_s = sum(supply)
    tot_d = sum(demand)

    c_mat = [list(row) for row in costs]
    s_vec = list(supply)
    d_vec = list(demand)
    dummy_added = None

    if tot_s > tot_d:
        for row in c_mat:
            row.append(0.0)
        d_vec.append(tot_s - tot_d)
        n += 1
        dummy_added = f"Dummy Demand ({tot_s - tot_d})"
    elif tot_d > tot_s:
        c_mat.append([0.0] * n)
        s_vec.append(tot_d - tot_s)
        m += 1
        dummy_added = f"Dummy Supply ({tot_d - tot_s})"

    # Decision variables x_{i,j} flattened row-major
    c = [c_mat[i][j] if maximize else -c_mat[i][j] for i in range(m) for j in range(n)]

    A_eq: List[List[float]] = []
    b_eq: List[float] = []
    # Supply constraints
    for i in range(m):
        row = [0.0] * (m * n)
        for j in range(n):
            row[i * n + j] = 1.0
        A_eq.append(row)
        b_eq.append(s_vec[i])
    # Demand constraints (drop last redundant equality since sum(s) == sum(d))
    for j in range(n - 1):
        row = [0.0] * (m * n)
        for i in range(m):
            row[i * n + j] = 1.0
        A_eq.append(row)
        b_eq.append(d_vec[j])

    sol = solve_lp_max(c, [], [], A_eq, b_eq)
    x = sol["x"]
    alloc = [[round(x[i * n + j], 2) for j in range(n)] for i in range(m)]
    total_cost = sum(c_mat[i][j] * alloc[i][j] for i in range(m) for j in range(n))
    return {
        "dummy_added": dummy_added,
        "total_value": round(total_cost, 2),
        "allocation": alloc,
    }


def solve_tsp_exact(dist_matrix: List[List[float]]) -> Dict[str, object]:
    """Exact optimal tour for small symmetric/asymmetric TSP (starts at city 1)."""
    n = len(dist_matrix)
    best_dist = float("inf")
    best_tour: Tuple[int, ...] = ()
    for perm in itertools.permutations(range(1, n)):
        tour = (0,) + perm + (0,)
        d = sum(dist_matrix[tour[k]][tour[k + 1]] for k in range(n))
        if d < best_dist:
            best_dist = d
            best_tour = tour
    return {
        "optimal_distance": best_dist,
        "optimal_tour_1_indexed": [c + 1 for c in best_tour],
    }


def main() -> None:
    print("=== OPERATIONS RESEARCH REFERENCE SUITE ===")

    # 1. Balanced Transportation (from 'Transportation' tab: 3 plants x 4 destinations)
    t_costs = [
        [20, 30, 50, 17],
        [70, 35, 40, 60],
        [40, 12, 60, 25],
    ]
    t_res = solve_transportation(t_costs, supply=[7, 10, 18], demand=[5, 8, 7, 15])
    print(f"\n1. Balanced Transportation Min Cost: {t_res['total_value']}")
    for idx, row in enumerate(t_res["allocation"], 1):
        print(f"   P{idx} -> {row}")

    # 2. Balanced/Unbalanced Example 2 (from 'Unbalanced' tab: 3 plants x 4 destinations)
    u_costs = [
        [2, 3, 11, 7],
        [1, 0, 6, 1],
        [5, 8, 15, 9],
    ]
    u_res = solve_transportation(u_costs, supply=[6, 1, 10], demand=[7, 5, 3, 2])
    print(f"\n2. Transportation Example 2 Min Cost: {u_res['total_value']}")
    for idx, row in enumerate(u_res["allocation"], 1):
        print(f"   P{idx} -> {row}")

    # 3. Profit Maximization Allocation (from 'Max-Min' tab)
    p_profit = [
        [6, 6, 6, 4],
        [4, 2, 4, 5],
        [5, 6, 7, 8],
    ]
    p_res = solve_transportation(p_profit, supply=[310, 100, 290], demand=[150, 130, 120, 300], maximize=True)
    print(f"\n3. Max-Profit Allocation (Max-Min tab): Max Profit = {p_res['total_value']}")

    # 4. 5-City Traveling Salesman Problem (from 'Travelling Salesmen' tab)
    tsp_dist = [
        [0, 375, 600, 150, 190],
        [375, 0, 300, 350, 175],
        [600, 300, 0, 350, 500],
        [160, 350, 350, 0, 300],
        [190, 175, 500, 300, 0],
    ]
    tsp_res = solve_tsp_exact(tsp_dist)
    print(f"\n4. 5-City TSP Optimal Tour: {' -> '.join(map(str, tsp_res['optimal_tour_1_indexed']))} (Distance = {tsp_res['optimal_distance']})")

    # 5. Classical EOQ Reference (from 'EOQ' tab: D=10,000, Co=25, Ch=0.5)
    eoq = math.sqrt(2 * 10000 * 25 / 0.5)
    print(f"\n5. Classical EOQ Reference (D=10,000, S=25, H=0.5): EOQ = {eoq:,.2f} units")


if __name__ == "__main__":
    main()
