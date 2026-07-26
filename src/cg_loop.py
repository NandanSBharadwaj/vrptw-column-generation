from route_generator import load_data, generate_route_pool
from rmp import solve_rmp
from pricing_heuristic import heuristic_pricing
from pricing_exact import exact_pricing

def column_generation(instance, initial_pool, max_iterations=50,
                       heuristic_attempts=20, exact_label_limit=150000,
                       verbose=True):
    pool = list(initial_pool)
    history = []
    mode_log = []

    for iteration in range(1, max_iterations + 1):
        result = solve_rmp(pool, instance, relax=True)
        obj_val = result["obj_val"]
        duals = result["duals"]
        history.append(obj_val)

        if verbose:
            print(f"Iter {iteration:2d} | LP obj = {obj_val:8.2f} | pool size = {len(pool)}", end="")

        # 1. Try heuristic pricing first (fast)
        new_routes = heuristic_pricing(instance, duals, n_attempts=heuristic_attempts)
        mode = "heuristic"

        # 2. Fall back to exact pricing only if heuristic found nothing
        if not new_routes:
            mode = "exact"
            new_routes = exact_pricing(instance, duals, label_limit=exact_label_limit, top_k=200)

        mode_log.append(mode)
        if verbose:
            print(f" | pricing = {mode} | found = {len(new_routes)}")

        if not new_routes:
            if verbose:
                print(f"\nConverged: exact pricing confirms no negative reduced-cost route "
                      f"(within this relaxation) at iteration {iteration}.")
            break

        existing = set(tuple(r) for r in pool)
        added = 0
        for route, rc in new_routes:
            if tuple(route) not in existing:
                pool.append(route)
                existing.add(tuple(route))
                added += 1

        if added == 0:
            if verbose:
                print(f"\nStalled: routes found but already in pool (iteration {iteration}).")
            break
    else:
        if verbose:
            print(f"\nStopped: hit max_iterations = {max_iterations}.")

    return pool, history, mode_log


if __name__ == "__main__":
    instance = load_data("../data/C101.txt")

    print("Building initial route pool...")
    initial_pool = generate_route_pool(instance, n_solutions=30)
    print(f"Initial pool size: {len(initial_pool)}\n")

    final_pool, history, mode_log = column_generation(instance, initial_pool, max_iterations=200)

    print("\n--- Summary ---")
    print(f"Starting LP objective: {round(history[0], 2)}")
    print(f"Final LP objective:    {round(history[-1], 2)}")
    print(f"Total improvement:     {round(history[0] - history[-1], 2)}")
    print(f"Final pool size:       {len(final_pool)}")
    print(f"Pricing modes used:    {mode_log}")
