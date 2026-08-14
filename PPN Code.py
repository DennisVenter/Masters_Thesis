import random
import csv
import os
import networkx as nx
import matplotlib.pyplot as plt

desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

csv_file = os.path.join(desktop_path, "simulation_output.csv")
graph_file = os.path.join(desktop_path, "simulation_network.png")

# Folder for step-by-step images
steps_folder = os.path.join(desktop_path, "network_steps")

# Create folder if it doesn't exist
os.makedirs(steps_folder, exist_ok=True)

# ----------------------------
# Initial goods
# ----------------------------
goods = []

for i in range(1, 41):
    goods.append({
        "name": str(i),
        "type": "machine" if i <= 20 else "consumption"
    })

# ----------------------------
# Helpers
# ----------------------------
def name(g):
    return g["name"]

def gtype(g):
    return g["type"]

def item_count(g):
    return len(name(g).split(","))

# ----------------------------
# TRACK USED WORK MACHINES
# ----------------------------
used_work_machines = set()

# ----------------------------
# LOGGING + GRAPH
# ----------------------------
log_rows = []

G = nx.DiGraph()

for g in goods:
    G.add_node(name(g), type=g["type"])

# ----------------------------
# GRID LAYOUT
# ----------------------------

ordered_nodes = list(G.nodes())

random.shuffle(ordered_nodes)

def generate_grid_positions(nodes, columns=10, x_spacing=3, y_spacing=3):

    positions = {}

    for index, node in enumerate(nodes):

        col = index % columns
        row = index // columns

        # Left to right, bottom to top
        x = col * x_spacing
        y = row * y_spacing

        positions[node] = (x, y)

    return positions

pos = generate_grid_positions(ordered_nodes)

# ----------------------------
# FUNCTION TO SAVE STEP IMAGE
# ----------------------------
def save_step_image(step_number):

    plt.figure(figsize=(16, 12))

    colors = [
        "skyblue" if G.nodes[n]["type"] == "machine"
        else "lightcoral"
        for n in G.nodes
    ]

    nx.draw(
        G,
        pos=pos,
        with_labels=True,
        node_color=colors,
        node_size=900,
        font_size=7,
        arrows=True,
        connectionstyle='arc3,rad=0.08'
    )

    plt.title(f"Goods Production Network - Step {step_number}")

    filename = os.path.join(
        steps_folder,
        f"step_{step_number:03d}.png"
    )

    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

# ----------------------------
# SIMULATION
# ----------------------------
for step in range(1, 51):

    # INPUT TYPE ALTERNATION RULE
    if step % 2 == 1:
        required_type = "machine"
    else:
        required_type = "consumption"

    # AVAILABLE WORK MACHINES
    machine_goods = [
        g for g in goods
        if g["type"] == "machine"
        and name(g) not in used_work_machines
    ]

    machine_count = len(machine_goods)

    if not machine_goods:
        print(f"Stopped at step {step}: no available work machines.")
        break

    # SELECT WORK MACHINE
    work_good = random.choice(machine_goods)
    work_items = item_count(work_good)

    remaining = [
        g for g in goods
        if g != work_good
    ]

    # ----------------------------
    # INPUT SELECTION
    # ----------------------------
    def select_first_input():

        r = random.random()

        if r < 0.5:
            preferred_sizes = [work_items]

        elif r < 0.8:
            preferred_sizes = [work_items - 1, work_items]

        else:
            small_sizes = [
                item_count(g)
                for g in remaining
                if g["type"] == required_type
                and item_count(g) <= work_items - 2
            ]

            if small_sizes:
                preferred_sizes = sorted(set(small_sizes))
            else:
                preferred_sizes = [work_items - 1, work_items, work_items - 2]

        # Try preferred sizes
        for size in preferred_sizes:

            if size <= 0:
                continue

            candidates = [
                g for g in remaining
                if g["type"] == required_type
                and item_count(g) == size
            ]

            if candidates:
                return random.choice(candidates)

        # Final fallback
        fallback_candidates = [
            g for g in remaining
            if g["type"] == required_type
        ]

        if not fallback_candidates:
            return None

        return random.choice(fallback_candidates)

    # ----------------------------
    # FIND VALID INPUT PAIR
    # ----------------------------
    success = False
    attempts = 0

    while not success and attempts < 50:

        attempts += 1

        first_input_good = select_first_input()

        if first_input_good is None:
            continue

        first_size = item_count(first_input_good)

        second_candidates = [
            g for g in remaining
            if g != first_input_good
            and g["type"] == required_type
            and item_count(g) == first_size
        ]

        if not second_candidates:
            continue

        second_input_good = random.choice(second_candidates)

        success = True

    if not success:
        continue

    # ----------------------------
    # INPUT ITEMS
    # ----------------------------
    first_items = name(first_input_good).split(",")
    second_items = name(second_input_good).split(",")

    combined_items = first_items + second_items

    # ----------------------------
    # 3-OUTPUT RULE
    # ----------------------------
    if len(first_items) >= 2 and len(second_items) >= 2:

        FirstRandomItem = random.choice(first_items)
        SecondRandomItem = random.choice(second_items)

        new_good_1_items = [FirstRandomItem, SecondRandomItem]

        new_good_2_items = combined_items.copy()
        new_good_2_items.remove(FirstRandomItem)

        new_good_3_items = combined_items.copy()
        new_good_3_items.remove(SecondRandomItem)

        new_goods = [
            {"name": ",".join(new_good_1_items), "type": required_type},
            {"name": ",".join(new_good_2_items), "type": required_type},
            {"name": ",".join(new_good_3_items), "type": required_type}
        ]

    else:

        new_goods = [
            {"name": ",".join(combined_items), "type": required_type}
        ]

    # ----------------------------
    # UPDATE STATE
    # ----------------------------
    used_work_machines.add(name(work_good))
    goods.extend(new_goods)

    # ----------------------------
    # LOGGING
    # ----------------------------
    for ng in new_goods:

        log_rows.append([
            step,
            name(work_good),
            gtype(work_good),
            name(first_input_good),
            gtype(first_input_good),
            name(second_input_good),
            gtype(second_input_good),
            ng["name"],
            ng["type"],
            name(work_good),
            gtype(work_good),
            machine_count
        ])

    # ----------------------------
    # UPDATE THE GRAPH
    # ----------------------------
    G.add_edge(name(first_input_good), name(work_good))
    G.add_edge(name(second_input_good), name(work_good))

    for ng in new_goods:

        G.add_node(ng["name"], type=ng["type"])
        G.add_edge(name(work_good), ng["name"])

    # ----------------------------
    # UPDATE ORDERED LAYOUT
    # ----------------------------
    for ng in new_goods:

        if ng["name"] not in ordered_nodes:
            ordered_nodes.append(ng["name"])

    pos = generate_grid_positions(ordered_nodes)

    # ----------------------------
    # SAVE IMAGE FOR THIS STEP
    # ----------------------------
    save_step_image(step)

# ----------------------------
# SAVE CSV
# ----------------------------
with open(csv_file, "w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow([
        "Step",
        "WorkMachineGood",
        "WorkType",
        "FirstInputGood",
        "FirstType",
        "SecondInputGood",
        "SecondType",
        "NewGoodCreated",
        "NewType",
        "RemovedGood",
        "RemovedType",
        "AvailableWorkMachineCount"
    ])

    writer.writerows(log_rows)

print(f"CSV saved to: {csv_file}")

# ----------------------------
# DRAW FINAL GRAPH
# ----------------------------
plt.figure(figsize=(16, 12))

colors = [
    "skyblue" if G.nodes[n]["type"] == "machine"
    else "lightcoral"
    for n in G.nodes
]

nx.draw(
    G,
    pos=pos,
    with_labels=True,
    node_color=colors,
    node_size=900,
    font_size=7,
    arrows=True,
    connectionstyle='arc3,rad=0.08'
)

plt.title("Goods Production Network")

plt.savefig(graph_file, dpi=300, bbox_inches="tight")
plt.close()

print(f"Graph saved to: {graph_file}")
print(f"Step-by-step images saved to: {steps_folder}")