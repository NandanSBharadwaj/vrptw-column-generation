import sys
from gurobipy import GRB
from route_generator import load_data, generate_route_pool, route_cost
from rmp import solve_rmp
from cg_loop import column_generation

if __name__ == "__main__":
    instance_file = sys.argv[1] if len(sys.argv) > 1 else "C101.txt"
    print(f"Using instance: {instance_file}")

    instance = load_data(f"../data/{instance_file}")

    print("Building initial route pool...")
    initial_pool = generate_route_pool(instance, n_solutions=30)

    print("Running column generation (this will take a while)...")
    final_pool, history, mode_log = column_generation(instance, initial_pool, max_iterations=300)

    print(f"\nLP bound after CG: {round(history[-1], 2)}")
    print(f"Pool size: {len(final_pool)}")

    print("\nSolving final Integer Program (exact partition, no double-coverage)...")
    int_result = solve_rmp(final_pool, instance, relax=False, exact_partition=True)

    if int_result["status"] != GRB.OPTIMAL:
        print(f"\n*** INFEASIBLE with exact partitioning (status {int_result['status']}) ***")
        print("The column pool doesn't contain a non-overlapping combination.")
        print("Falling back to set-covering (may double-cover some customers)...")
        int_result = solve_rmp(final_pool, instance, relax=False, exact_partition=False)

    print(f"\nInteger objective (total distance): {round(int_result['obj_val'], 2)}")
    print(f"Number of vehicles used: {len(int_result['chosen_routes'])}")
    print(f"LP bound was: {round(history[-1], 2)}  ->  Integrality gap: "
          f"{round(int_result['obj_val'] - history[-1], 2)} "
          f"({round(100*(int_result['obj_val']-history[-1])/history[-1], 2)}%)")

    all_c = [c for r in int_result["chosen_routes"] for c in r]
    print(f"\nCoverage check: {len(all_c)} visits, {len(set(all_c))} unique customers "
          f"({'CLEAN' if len(all_c) == len(set(all_c)) else 'HAS DUPLICATES'})")

    print("\nRoutes:")
    for i, route in enumerate(int_result["chosen_routes"], 1):
        print(f"  Vehicle {i}: depot -> {' -> '.join(map(str, route))} -> depot "
              f"(cost {round(route_cost(route, instance), 2)})")
