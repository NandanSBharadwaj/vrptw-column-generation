import vrplib
import numpy as np
import random

def load_data(path):
    instance = vrplib.read_instance(path, instance_format="solomon")
    return instance

def route_feasible_insert(route, cust, pos, instance):
    """Check if inserting `cust` at index `pos` in `route` keeps it feasible
    (capacity + time windows). Route excludes depot (0); depot implied at both ends."""
    demand = instance["demand"]
    tw = instance["time_window"]
    service = instance["service_time"]
    dist = instance["edge_weight"]
    capacity = instance["capacity"]

    trial = route[:pos] + [cust] + route[pos:]

    # Capacity check
    if sum(demand[c] for c in trial) > capacity:
        return False, None

    # Time window check: simulate the route from depot
    t = 0
    prev = 0  # depot
    for c in trial:
        t += dist[prev][c]
        if t > tw[c][1]:          # arrived after due time -> infeasible
            return False, None
        t = max(t, tw[c][0])      # wait if arrived early
        t += service[c]
        prev = c
    # return to depot must also respect depot's due time
    t += dist[prev][0]
    if t > tw[0][1]:
        return False, None

    return True, trial

def route_cost(route, instance):
    dist = instance["edge_weight"]
    prev = 0
    total = 0
    for c in route:
        total += dist[prev][c]
        prev = c
    total += dist[prev][0]
    return total

def greedy_insertion_construction(instance, randomize=True, seed=None):
    """Builds a full set of routes covering all customers using
    cheapest-feasible-insertion, with randomized tie-breaking for diversity."""
    if seed is not None:
        random.seed(seed)

    n_customers = len(instance["node_coord"]) - 1
    unvisited = list(range(1, n_customers + 1))
    if randomize:
        random.shuffle(unvisited)

    routes = []

    while unvisited:
        route = [unvisited.pop(0)]  # seed new route with one customer
        improved = True
        while improved and unvisited:
            improved = False
            best = None  # (insertion_cost_increase, cust, pos, trial_route)
            candidates = unvisited if not randomize else random.sample(
                unvisited, min(len(unvisited), 15)  # limit search for speed
            )
            for cust in candidates:
                for pos in range(len(route) + 1):
                    ok, trial = route_feasible_insert(route, cust, pos, instance)
                    if ok:
                        cost_before = route_cost(route, instance)
                        cost_after = route_cost(trial, instance)
                        delta = cost_after - cost_before
                        if best is None or delta < best[0]:
                            best = (delta, cust, pos, trial)
            if best is not None:
                _, cust, pos, trial = best
                route = trial
                unvisited.remove(cust)
                improved = True
        routes.append(route)

    return routes

def generate_route_pool(instance, n_solutions=30, seed_base=0):
    """Runs the construction heuristic multiple times with different
    random seeds/orderings to build a diverse pool of candidate routes."""
    pool = set()
    for i in range(n_solutions):
        routes = greedy_insertion_construction(instance, randomize=True, seed=seed_base + i)
        for r in routes:
            pool.add(tuple(r))  # dedupe identical routes across runs
    return [list(r) for r in pool]

if __name__ == "__main__":
    instance = load_data("../data/C101.txt")

    print("Building initial route pool (this may take a minute)...")
    pool = generate_route_pool(instance, n_solutions=30)

    print(f"Generated {len(pool)} unique candidate routes")
    print("Example route:", pool[0])
    print("Example route cost:", round(route_cost(pool[0], instance), 2))

    # Quick sanity check: does at least one full solution cover all customers?
    all_customers = set(range(1, len(instance["node_coord"])))
    covered = set()
    for r in pool:
        covered.update(r)
    print(f"Customers covered across pool: {len(covered)} / {len(all_customers)}")
