import vrplib

instance = vrplib.read_instance("../data/C101.txt", instance_format="solomon")

print("Instance name:", instance["name"])
print("Vehicles:", instance["vehicles"])
print("Capacity:", instance["capacity"])
print("Number of nodes (incl. depot):", len(instance["node_coord"]))
print("First 3 demands:", instance["demand"][:3])
print("First 3 time windows:", instance["time_window"][:3])
print("Distance matrix shape:", instance["edge_weight"].shape)
