import random
import sympy
import os
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# Specify the path to the desktop for the output file
desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop', 'output.txt')

class Agent:
    def __init__(self, name, location, energy=0, internals=None):
        self.name = name
        self.location = location
        self.energy = energy
        self.internals = internals

    def move(self):
        # Generate a random location in a 10x10 grid
        self.location = (random.randint(1, 10), random.randint(1, 10))

    def remove_duplicate_internals(self):
        unique_internals = []
        for internal in self.internals:
            if internal not in unique_internals:
                unique_internals.append(internal)
        self.internals = unique_internals

class Technology:
    def __init__(self, name, uses, location):
        self.name = name
        self.location = location
        self.uses = uses
        self.relevancy = []  # List to store relevancy for each element in uses
        for use in uses:
            relevancy_use = [1] * len(use)  # Initialize relevancy for each element in use to 1
            self.relevancy.append(relevancy_use)

    def remove_irrelevant_symbols(self):
        for i in range(len(self.uses)):
            self.uses[i] = [symbol for j, symbol in enumerate(self.uses[i]) if self.relevancy[i][j] != 0]
            self.relevancy[i] = [relev for relev in self.relevancy[i] if relev != 0]
        self.remove_irrelevant_uses()

    def remove_irrelevant_uses(self):
        # Remove uses with all relevancy values at 0
        uses_to_remove = [i for i, relevancy in enumerate(self.relevancy) if all(r == 0 for r in relevancy)]
        for index in sorted(uses_to_remove, reverse=True):
            del self.uses[index]
            del self.relevancy[index]

# Create agents
agents = []
for i in range(1, 26):
    name = "agent" + str(i).zfill(2)  # Ensure two-digit agent names
    location = (random.randint(1, 10), random.randint(1, 10))  # Assign random location in a 10x10 grid
    internals = [[sympy.symbols('a')], [random.choice(sympy.symbols('b:z'))]]  # Assign internals as a list of lists
    agents.append(Agent(name, location, internals=internals))

# Create technologies
technologies = []
grid_locations = [(x, y) for x in range(1, 11) for y in range(1, 11)]
for i in range(1, 101):
    location = grid_locations.pop(0)  # Assign unique location in a 10x10 grid
    name = f"Technology{len(technologies) + 1}"
    uses = [[sympy.Symbol('a')]]  # Ensure each use is a list
    technologies.append(Technology(name, uses, location))
for i in range(101, 126):
    agent_index = i - 101
    agent_last_internal = agents[agent_index].internals[-1]  # Corrected line
    location = (random.randint(1, 10), random.randint(1, 10))
    name = f"Technology{len(technologies) + 1}"
    uses = [agent_last_internal]  # Ensure each use is a list
    technologies.append(Technology(name, uses, location))

# Dictionaries to store agent energies and average number of symbols per internal over time
energy_over_time = {agent.name: [] for agent in agents}
avg_symbols_per_internal_over_time = {agent.name: [] for agent in agents}
technologies_over_time = []
avg_symbols_per_technology_over_time = []  # New list to store the average number of symbols per technology over time

# List to store positions of agents and technologies over time
agents_positions = []
technologies_positions = []

# Redirect print statements to an output file on the desktop
with open(desktop_path, 'w') as f:
    # Simulation for 35 time steps
    for step in range(1, 36):
        f.write("\n")
        f.write("\n")
        f.write(f"TIME STEP {step}:\n")
        f.write("\n")

        # Reduce relevancy of each symbol by d = 0.01 at the start of each timestep
        for technology in technologies:
            for i in range(len(technology.relevancy)):
                technology.relevancy[i] = [max(0, relev - 0.01) for relev in technology.relevancy[i]]
            technology.remove_irrelevant_symbols()

        # Record the positions of agents and technologies
        agents_positions.append([agent.location for agent in agents])
        technologies_positions.append([tech.location for tech in technologies])

        # Print details of each agent then print details of each technology
        for agent in agents:
            f.write(f"I'm {agent.name}, my location is {agent.location}, my energy is {agent.energy}, my internals are {agent.internals}\n")
            # Check if a technology is at the same location as the agent
            matching_technologies = [tech for tech in technologies if tech.location == agent.location]
            f.write("  I see the following technologies at my location:\n")
            for tech in matching_technologies:
                f.write(f"   {tech.name}\n")
            max_points = -1
            best_technology = None
            best_internal = None
            for technology in matching_technologies:
                f.write(f"      {technology.name} has uses {technology.uses}\n")
                # Calculate points for each internal list
                for internal_list in agent.internals:
                    points = 0
                    counted_symbols = set()  # To track symbols already counted
                    for use in technology.uses:
                        for element in internal_list:
                            if element in use and element not in counted_symbols:
                                points += 1
                                counted_symbols.add(element)  # Add the symbol to counted set
                        f.write(f"            If I use internal {internal_list} then I would get {points} points\n")
                    if points > max_points:
                        max_points = points
                        best_technology = technology
                        best_internal = internal_list
            if best_technology:
                f.write(f"      The best overall technology and internal combination is {best_technology.name} (with uses {best_technology.uses}) and internal {best_internal} giving {max_points} points\n")
                # Update energy of the agent with max_points
                agent.energy += max_points
                f.write(f"      My energy is updated by {max_points} points to {agent.energy}\n")
                # Update relevancy to 1 if the symbol is in the best overall selected internal
                for use in best_technology.uses:
                    for i, symbol in enumerate(use):
                        if symbol in best_internal:
                            best_technology.relevancy[best_technology.uses.index(use)][i] = 1
            else:
                f.write("  No suitable technology found.\n")
        for technology in technologies:
            f.write(f"{technology.name} is located at {technology.location}, its uses are {technology.uses}, relevancies for these uses are:\n")
            for i, use in enumerate(technology.uses):
                for j, element in enumerate(use):
                    f.write(f"  {element} = {technology.relevancy[i][j]}\n")

        # Dictionary to track agents at each location
        agents_at_location = {}

        for agent in agents:
            agent.move()
            # Check if another agent is at the same location
            if agent.location in agents_at_location:
                agents_at_location[agent.location].append(agent)
            else:
                agents_at_location[agent.location] = [agent]

        # Update internals for agents at the same location and create a new technology with the same new internal and location
        for location, agent_list in agents_at_location.items():
            if len(agent_list) > 1:
                f.write(f"\nAgents at location {location}:\n")
                for agent in agent_list:
                    f.write(f"  {agent.name} with internals {agent.internals}\n")
                selected_agents = random.sample(agent_list, 2)
                f.write(f"Selected agents: {selected_agents[0].name} and {selected_agents[1].name}\n")

                # Determine unique internals for each agent
                unique_internals_0 = [internal for internal in selected_agents[0].internals if internal not in selected_agents[1].internals]
                unique_internals_1 = [internal for internal in selected_agents[1].internals if internal not in selected_agents[0].internals]

                if not unique_internals_0 and not unique_internals_1:
                    f.write("No unique internals found between the selected agents.\n")
                else:
                    new_internal_set = set()
                    if unique_internals_0:
                        selected_internal_0 = random.choice(unique_internals_0)
                        f.write(f"  {selected_agents[0].name} selected internal {selected_internal_0}\n")
                        new_internal_set.update(selected_internal_0)
                    else:
                        f.write(f"  {selected_agents[0].name} found no unique internal.\n")

                    if unique_internals_1:
                        selected_internal_1 = random.choice(unique_internals_1)
                        f.write(f"  {selected_agents[1].name} selected internal {selected_internal_1}\n")
                        new_internal_set.update(selected_internal_1)
                    else:
                        f.write(f"  {selected_agents[1].name} found no unique internal.\n")

                    if new_internal_set:
                        new_internal = list(new_internal_set)
                        new_internal_length = len(new_internal)
                        all_have_sufficient_energy = all(agent.energy >= new_internal_length for agent in selected_agents)

                        if all_have_sufficient_energy:
                            for agent in selected_agents:  # Only add the new internal to the selected agents
                                f.write(f"{agent.name}'s energy before collaboration: {agent.energy}\n")
                                agent.internals.append(new_internal)  # Assign new internal as a list
                                agent.energy -= new_internal_length
                                f.write(f"{agent.name}'s energy after collaboration: {agent.energy}\n")
                            f.write(f"Collaboration successful, new internal added to selected agents, new technology created: {new_internal}\n")
                            # Create a new technology with the same new internal
                            new_technology_name = f"Technology{len(technologies) + 1}"
                            new_technology = Technology(new_technology_name, [new_internal], location)
                            technologies.append(new_technology)
                        else:
                            f.write("Not all selected agents have sufficient energy to add the new internal and create the technology.\n")

        # Sort internals in alphabetical order and convert strings back to symbols
        for agent in agents:
            for i, internal_list in enumerate(agent.internals):
                sorted_internals = sorted(internal_list, key=lambda x: str(x))
                agent.internals[i] = [sympy.symbols(str(sym)) for sym in sorted_internals]

        # Remove duplicate internals that might have resulted from the process of creating a technology which already exists
        for agent in agents:
            agent.remove_duplicate_internals()

        # Record the energy of each agent at the current time step
        for agent in agents:
            energy_over_time[agent.name].append(agent.energy)

        # Record the average number of symbols per internal for each agent
        for agent in agents:
            total_symbols = sum(len(internal_list) for internal_list in agent.internals)
            avg_symbols_per_internal = total_symbols / len(agent.internals)
            avg_symbols_per_internal_over_time[agent.name].append(avg_symbols_per_internal)

        # Record the number of relevant technologies
        relevant_technologies = sum(1 for tech in technologies if any(tech.relevancy))
        technologies_over_time.append(relevant_technologies)

        # Record the average number of symbols per technology
        total_symbols = sum(len(use) for tech in technologies for use in tech.uses)
        avg_symbols_per_technology = total_symbols / len(technologies) if technologies else 0
        avg_symbols_per_technology_over_time.append(avg_symbols_per_technology)

# Function to update the plots for animation
def update_plot(frame, energy_lines, symbol_lines, tech_line, symbol_tech_line, agent_scat, tech_scat):
    for agent_name, line in energy_lines.items():
        line.set_data(range(1, frame + 1), energy_over_time[agent_name][:frame])
    for agent_name, line in symbol_lines.items():
        line.set_data(range(1, frame + 1), avg_symbols_per_internal_over_time[agent_name][:frame])
    tech_line.set_data(range(1, frame + 1), technologies_over_time[:frame])
    symbol_tech_line.set_data(range(1, frame + 1), avg_symbols_per_technology_over_time[:frame])

    agent_locations = agents_positions[frame-1]
    tech_locations = technologies_positions[frame-1]

    # Adjust technology locations to avoid overlap
    adjusted_tech_locations = []
    for loc in tech_locations:
        count = tech_locations.count(loc)
        if count > 1:
            for i in range(count):
                adjusted_tech_locations.append((loc[0] + 0.1 * i, loc[1] + 0.1 * i))
        else:
            adjusted_tech_locations.append(loc)

    tech_scat.set_offsets(adjusted_tech_locations)
    agent_scat.set_offsets(agent_locations)

    return list(energy_lines.values()) + list(symbol_lines.values()) + [tech_line, symbol_tech_line, agent_scat, tech_scat]

# Create the figure and axes for the animation
fig, axs = plt.subplots(3, 2, figsize=(15, 15))

# Plot the energy of each agent over time
energy_lines = {}
axs[0, 0].set_title('Energy of Each Agent Over Time')
axs[0, 0].set_xlabel('Time Step')
axs[0, 0].set_ylabel('Energy')
for agent_name, energies in energy_over_time.items():
    line, = axs[0, 0].plot([], [], label=agent_name)
    energy_lines[agent_name] = line
axs[0, 0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
axs[0, 0].set_xlim(1, 35)
axs[0, 0].set_ylim(0, max(max(energies) for energies in energy_over_time.values()) + 10)

# Plot the average number of symbols per internal for each agent over time
symbol_lines = {}
axs[0, 1].set_title('Average Number of Symbols per Internal for Each Agent Over Time')
axs[0, 1].set_xlabel('Time Step')
axs[0, 1].set_ylabel('Average Number of Symbols per Internal')
for agent_name, avg_symbols in avg_symbols_per_internal_over_time.items():
    line, = axs[0, 1].plot([], [], label=agent_name)
    symbol_lines[agent_name] = line
axs[0, 1].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
axs[0, 1].set_xlim(1, 35)
axs[0, 1].set_ylim(0, max(max(avg_symbols) for avg_symbols in avg_symbols_per_internal_over_time.values()) + 1)

# Plot the number of relevant technologies over time
axs[1, 0].set_title('Number of Relevant Technologies Over Time')
axs[1, 0].set_xlabel('Time Step')
axs[1, 0].set_ylabel('Number of Relevant Technologies')
tech_line, = axs[1, 0].plot([], [], label='Number of Relevant Technologies', color='green')
axs[1, 0].set_xlim(1, 35)
axs[1, 0].set_ylim(0, max(technologies_over_time) + 1)
axs[1, 0].legend()

# Plot the average number of symbols per technology over time
axs[1, 1].set_title('Average Number of Symbols per Technology Over Time')
axs[1, 1].set_xlabel('Time Step')
axs[1, 1].set_ylabel('Average Number of Symbols per Technology')
symbol_tech_line, = axs[1, 1].plot([], [], label='Average Number of Symbols per Technology', color='blue')
axs[1, 1].set_xlim(1, 35)
axs[1, 1].set_ylim(0, max(avg_symbols_per_technology_over_time) + 1)
axs[1, 1].legend()

# Plot the locations of agents and technologies
axs[2, 0].set_title('Locations of Agents and Technologies')
axs[2, 0].set_xlim(0.5, 10.5)
axs[2, 0].set_ylim(0.5, 10.5)
axs[2, 0].set_xticks(range(1, 11))
axs[2, 0].set_yticks(range(1, 11))
axs[2, 0].set_aspect('equal', 'box')  # Ensure the aspect ratio is equal
tech_scat = axs[2, 0].scatter([], [], c='blue', s=12, marker='s', zorder=1)  # Adjusted size
agent_scat = axs[2, 0].scatter([], [], c='red', s=50, label='Agents', zorder=2)
axs[2, 0].legend(bbox_to_anchor=(1.05, 0.5), loc='center left', borderaxespad=0.)

# Create the animation
ani = animation.FuncAnimation(fig, update_plot, frames=range(1, 36), fargs=(energy_lines, symbol_lines, tech_line, symbol_tech_line, agent_scat, tech_scat), interval=200, blit=True, repeat=False)

plt.tight_layout()
plt.show()
