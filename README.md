# VRPTW Column Generation Solver

An implementation of exact and heuristic column generation for the
Vehicle Routing Problem with Time Windows (VRPTW), using Gurobi for
the Restricted Master Problem and a hybrid heuristic + exact
(SPPRC labeling) pricing subproblem.

## Results

| Instance | Geography | Iterations | LP Bound | Integer Solution | Vehicles | Integrality Gap |
|---|---|---|---|---|---|---|
| C101 | Clustered | 153 | 828.94 | 828.94 | 10 | 0.00% |
| R101 | Random | 24 | 1636.39 | 1645.70 | 20 | 0.57% |
| RC101 | Mixed | 34 | 1589.28 | 1683.46 | 16 | 5.93% |

C101's integer solution matches the literature's best-known optimal
value for this instance.

![C101 Solution](src/c101_solution.png)

## Approach

1. **Data parsing** — Solomon benchmark instances loaded via `vrplib`
2. **Initial route pool** — randomized greedy insertion heuristic
3. **Restricted Master Problem** — set-covering LP formulated in Gurobi
4. **Pricing subproblem** — hybrid approach:
   - Fast heuristic search for negative reduced-cost routes
   - Falls back to an exact SPPRC labeling algorithm (non-elementary,
     with 2-cycle elimination) when the heuristic finds nothing
5. **Column generation loop** — iterates RMP ↔ pricing until convergence
6. **Integer recovery** — final IP solved over generated columns
   (price-and-branch), with exact-partition constraints to avoid
   redundant customer coverage

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Requires a Gurobi license (free for academic use).

## Usage

```bash
cd src
python integer_solve.py C101.txt
python visualize_routes.py
```

## Notes and limitations

- Pricing uses a non-elementary SPPRC relaxation, not full elementary
  route enforcement — for C101 this reached the same bound as the
  literature's elementary results, but this won't hold for all instances.
- Integer recovery is price-and-branch, not full branch-and-price
  (no re-pricing at branch nodes) — sufficient to reach known-optimal
  on C101, but not guaranteed exact on harder instances (see RC101's
  5.93% gap).
