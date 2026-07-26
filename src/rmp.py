import gurobipy as gp
from gurobipy import GRB
from route_generator import route_cost

def solve_rmp(pool, instance, relax=True, verbose=False, exact_partition=False):
    """
    exact_partition: if True (only meaningful when relax=False), uses '== 1'
    coverage constraints instead of '>= 1', forcing each customer to be
    served exactly once (no redundant double-coverage).
    """
    n_customers = len(instance["node_coord"]) - 1
    customers = range(1, n_customers + 1)

    m = gp.Model("RMP")
    if not verbose:
        m.setParam("OutputFlag", 0)

    var_type = GRB.CONTINUOUS if relax else GRB.BINARY
    x = {}
    for r_idx, route in enumerate(pool):
        cost = route_cost(route, instance)
        x[r_idx] = m.addVar(lb=0.0, ub=1.0, obj=cost, vtype=var_type, name=f"x_{r_idx}")

    m.modelSense = GRB.MINIMIZE

    coverage_constrs = {}
    for cust in customers:
        covering_routes = [r_idx for r_idx, route in enumerate(pool) if cust in route]
        if not covering_routes:
            raise ValueError(f"Customer {cust} is not covered by any route in the pool!")
        expr = gp.quicksum(x[r_idx] for r_idx in covering_routes)
        if exact_partition and not relax:
            coverage_constrs[cust] = m.addConstr(expr == 1, name=f"cover_{cust}")
        else:
            coverage_constrs[cust] = m.addConstr(expr >= 1, name=f"cover_{cust}")

    m.optimize()

    result = {
        "model": m,
        "x": x,
        "obj_val": m.ObjVal if m.status == GRB.OPTIMAL else None,
        "duals": None,
        "chosen_routes": None,
        "status": m.status,
    }

    if relax and m.status == GRB.OPTIMAL:
        result["duals"] = {cust: coverage_constrs[cust].Pi for cust in customers}

    if not relax and m.status == GRB.OPTIMAL:
        result["chosen_routes"] = [pool[r_idx] for r_idx in x if x[r_idx].X > 0.5]

    return result
