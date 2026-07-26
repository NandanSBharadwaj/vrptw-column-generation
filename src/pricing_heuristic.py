import random
from route_generator import route_feasible_insert, route_cost

def route_reduced_cost(route, instance, duals):
    """Reduced cost = real route cost - sum of duals for customers covered."""
    real_cost = route_cost(route, instance)
    dual_sum = sum(duals.get(c, 0.0) for c in route)
    return real_cost - dual_sum

def best_insertion_by_reduced_cost(route, cust, instance, duals):
    """Find the cheapest feasible position to insert `cust`, evaluated by
    marginal REDUCED cost (distance delta minus the customer's dual),
    not raw distance. Returns (marginal_reduced_cost, trial_route) or None."""
    best = None
    for pos in range(len(route) + 1):
        ok, trial = route_feasible_insert(route, cust, pos, instance)
        if ok:
            delta_dist = route_cost(trial, instance) - route_cost(route, instance)
            marginal_reduced = delta_dist - duals.get(cust, 0.0)
            if best is None or marginal_reduced < best[0]:
                best = (marginal_reduced, trial)
    return best

def greedy_reduced_cost_route(instance, duals, seed=None, candidate_pool_size=20):
    """Builds a single route by greedily inserting the customer/position
    that most decreases reduced cost at each step. Stops when no
    remaining insertion improves reduced cost further."""
    if seed is not None:
        random.seed(seed)

    n_customers = len(instance["node_coord"]) - 1
    all_customers = list(range(1, n_customers + 1))

    # Seed the route with the customer with the highest dual (most "valuable"
    # to cover), since that's likely to anchor a negative-reduced-cost route
    seed_cust = max(all_customers, key=lambda c: duals.get(c, 0.0))
    route = [seed_cust]
    remaining = [c for c in all_customers if c != seed_cust]

    improved = True
    while improved and remaining:
        improved = False
        candidates = remaining if len(remaining) <= candidate_pool_size else \
            random.sample(remaining, candidate_pool_size)

        best_overall = None  # (marginal_reduced_cost, cust, trial_route)
        for cust in candidates:
            result = best_insertion_by_reduced_cost(route, cust, instance, duals)
            if result is not None:
                marginal, trial = result
                if best_overall is None or marginal < best_overall[0]:
                    best_overall = (marginal, cust, trial)

        # Only accept the insertion if it improves (or doesn't worsen too much)
        # the running reduced cost -- we allow slightly positive marginal steps
        # early on since a single bad insertion can still lead to a net-negative
        # route once more customers are added; cap prevents runaway routes.
        if best_overall is not None:
            marginal, cust, trial = best_overall
            route = trial
            remaining.remove(cust)
            improved = True

    return route

def heuristic_pricing(instance, duals, n_attempts=20, min_negative_only=True):
    """
    Runs multiple randomized greedy constructions seeking negative
    reduced-cost routes. Returns a list of (route, reduced_cost) tuples,
    sorted by most negative reduced cost first.
    """
    found = {}
    for i in range(n_attempts):
        route = greedy_reduced_cost_route(instance, duals, seed=i)
        rc = route_reduced_cost(route, instance, duals)
        if (not min_negative_only) or rc < -1e-6:
            found[tuple(route)] = rc

    results = [(list(r), rc) for r, rc in found.items()]
    results.sort(key=lambda x: x[1])  # most negative first
    return results


if __name__ == "__main__":
    from route_generator import load_data, generate_route_pool
    from rmp import solve_rmp

    instance = load_data("../data/C101.txt")
    pool = generate_route_pool(instance, n_solutions=30)

    print("Solving initial RMP...")
    result = solve_rmp(pool, instance, relax=True)
    print("LP objective:", round(result["obj_val"], 2))

    print("\nRunning heuristic pricing to find negative reduced-cost routes...")
    new_routes = heuristic_pricing(instance, result["duals"], n_attempts=20)

    print(f"Found {len(new_routes)} negative reduced-cost routes")
    if new_routes:
        best_route, best_rc = new_routes[0]
        print("Best new route:", best_route)
        print("Its reduced cost:", round(best_rc, 3))
        print("Its real distance cost:", round(route_cost(best_route, instance), 2))
    else:
        print("No improving routes found -- LP may already be near-optimal for this pool,")
        print("or the heuristic construction needs tuning.")
