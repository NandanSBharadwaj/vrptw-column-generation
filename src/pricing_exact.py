class Label:
    __slots__ = ('node', 'cost', 'time', 'load', 'path')
    def __init__(self, node, cost, time, load, path):
        self.node = node
        self.cost = cost
        self.time = time
        self.load = load
        self.path = path  # list of visited nodes including depot at index 0

def dominates(l1, l2):
    """l1 dominates l2 if it's no worse in all resources, strictly better in >=1."""
    return (l1.cost <= l2.cost and l1.time <= l2.time and l1.load <= l2.load and
            (l1.cost < l2.cost - 1e-9 or l1.time < l2.time - 1e-9 or l1.load < l2.load - 1e-9))

def exact_pricing(instance, duals, label_limit=150000, top_k=200):
    """
    Exact (non-elementary, 2-cycle-eliminated) SPPRC labeling algorithm.
    Searches for negative reduced-cost routes given current duals.

    Returns a list of (route, reduced_cost) tuples, best-first, up to top_k,
    or an empty list if none exist (within the label_limit budget).
    """
    dist = instance["edge_weight"]
    tw = instance["time_window"]
    demand = instance["demand"]
    service = instance["service_time"]
    capacity = instance["capacity"]
    n = len(instance["node_coord"]) - 1
    depot_due = tw[0][1]

    labels_at = {i: [] for i in range(n + 1)}
    start = Label(node=0, cost=0.0, time=0.0, load=0.0, path=[0])
    labels_at[0].append(start)
    queue = [start]

    found_routes = {}  # route tuple -> reduced_cost
    processed = 0

    while queue and processed < label_limit:
        label = queue.pop()
        processed += 1

        for j in range(1, n + 1):
            if label.path[-1] == j:
                continue
            if len(label.path) >= 2 and label.path[-2] == j:  # 2-cycle elimination
                continue

            new_load = label.load + demand[j]
            if new_load > capacity:
                continue
            arrival = label.time + dist[label.node][j]
            if arrival > tw[j][1]:
                continue
            start_service = max(arrival, tw[j][0])
            new_time = start_service + service[j]
            new_cost = label.cost + dist[label.node][j] - duals.get(j, 0.0)

            new_label = Label(j, new_cost, new_time, new_load, label.path + [j])

            dominated = False
            keep = []
            for existing in labels_at[j]:
                if dominates(existing, new_label):
                    dominated = True
                    break
                if not dominates(new_label, existing):
                    keep.append(existing)
            if dominated:
                continue

            labels_at[j] = keep
            labels_at[j].append(new_label)
            queue.append(new_label)

            return_time = new_time + dist[j][0]
            if return_time <= depot_due:
                total_reduced_cost = new_cost + dist[j][0]
                if total_reduced_cost < -1e-6:
                    route = tuple(new_label.path[1:])  # exclude depot
                    if route not in found_routes or total_reduced_cost < found_routes[route]:
                        found_routes[route] = total_reduced_cost

    results = [(list(r), rc) for r, rc in found_routes.items()]
    results.sort(key=lambda x: x[1])
    return results[:top_k]
