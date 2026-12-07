import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import gradio as gr

# Generate a random forest
def generate_forest(size, density):
    forest = []

    for row in range(size):
        new_row = []

        for col in range(size):
            if random.random() < density / 100:
                new_row.append(1)
            else:
                new_row.append(0)

        forest.append(new_row)

    return forest


# Start a fire at a selected location
def ignite_fire(forest, row, col):
    size = len(forest)

    if 0 <= row < size and 0 <= col < size:
        if forest[row][col] == 1:
            forest[row][col] = 2

    return forest

# Calculate the probability of fire spreading
def fire_probability(moisture, wind_speed, wind_direction, dr, dc):
    probability = 0.8 * (1 - moisture / 100)

    wind_directions = {
        "North": (-1, 0),
        "South": (1, 0),
        "East": (0, 1),
        "West": (0, -1)
    }

    if (dr, dc) == wind_directions.get(wind_direction):
        probability *= 1 + wind_speed / 100

    return max(0, min(probability, 1))


# Spread the fire by one time step
def spread_fire(forest, moisture, wind_speed, wind_direction):
    size = len(forest)
    new_forest = [row.copy() for row in forest]

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for row in range(size):
        for col in range(size):

            if forest[row][col] == 2:
                new_forest[row][col] = 3

                for dr, dc in directions:
                    nr = row + dr
                    nc = col + dc

                    if 0 <= nr < size and 0 <= nc < size:
                        if forest[nr][nc] == 1:

                            probability = fire_probability(
                                moisture, wind_speed,
                                wind_direction, dr, dc
                            )

                            if random.random() < probability:
                                new_forest[nr][nc] = 2

    return new_forest

# Calculate forest statistics
def calculate_statistics(forest):
    healthy = sum(row.count(1) for row in forest)
    burning = sum(row.count(2) for row in forest)
    burned = sum(row.count(3) for row in forest)

    total = healthy + burning + burned

    if total > 0:
        destroyed = burned / total * 100
        remaining = healthy / total * 100
    else:
        destroyed = 0
        remaining = 0

    return healthy, burning, burned, destroyed, remaining


# Display the forest
def draw_forest(ax, forest, title):
    colors = ListedColormap([
        "tan", "forestgreen", "orangered",
        "black", "lightblue"
    ])

    ax.imshow(forest, cmap=colors, vmin=0, vmax=4)
    ax.set_title(title)
    ax.axis("off")

    legend = [
        Patch(color="forestgreen", label="Healthy"),
        Patch(color="orangered", label="Burning"),
        Patch(color="black", label="Burned"),
        Patch(color="tan", label="Empty"),
        Patch(color="lightblue", label="Firebreak")
    ]

    ax.legend(
        handles=legend,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.03),
        ncol=3
    )


# Run the live wildfire simulation
def run_live_simulation(density, moisture, wind_speed,
                        wind_direction, steps, seed):

    random.seed(int(seed))
    forest = generate_forest(30, density)

    # Find the tree closest to the centre
    trees = []

    for row in range(30):
        for col in range(30):
            if forest[row][col] == 1:
                trees.append((row, col))

    if trees:
        row, col = min(
            trees,
            key=lambda p: abs(p[0] - 15) + abs(p[1] - 15)
        )

        ignite_fire(forest, row, col)

    healthy_history = []
    burning_history = []
    burned_history = []

    for step in range(int(steps) + 1):

        healthy, burning, burned, destroyed, remaining = calculate_statistics(forest)

        healthy_history.append(healthy)
        burning_history.append(burning)
        burned_history.append(burned)

        # Forest visualization
        fig1, ax1 = plt.subplots(figsize=(6, 6))

        draw_forest(
            ax1, forest,
            f"Wildfire Simulation - Step {step}"
        )

        fig1.tight_layout()
        plt.close(fig1)

        # Statistics graph
        fig2, ax2 = plt.subplots(figsize=(8, 4))

        ax2.plot(healthy_history, color="forestgreen",
                 label="Healthy trees")

        ax2.plot(burning_history, color="orangered",
                 label="Burning trees")

        ax2.plot(burned_history, color="black",
                 label="Burned trees")

        ax2.set_xlabel("Time step")
        ax2.set_ylabel("Number of trees")
        ax2.set_title("Wildfire Spread Over Time")
        ax2.set_xlim(0, int(steps))
        ax2.legend()
        ax2.grid(alpha=0.3)

        fig2.tight_layout()
        plt.close(fig2)

        # Determine simulation status
        if not trees:
            status = "No trees available to ignite."
        elif burning == 0:
            status = "Fire extinguished."
        elif step == int(steps):
            status = "Simulation limit reached."
        else:
            status = "Fire spreading..."

        results = f"""
Status: {status}
Time step: {step}/{int(steps)}

Healthy trees: {healthy}
Burning trees: {burning}
Burned trees: {burned}

Forest destroyed: {destroyed:.2f}%
Healthy trees remaining: {remaining:.2f}%
"""

        yield fig1, fig2, results

        if burning == 0 or step == int(steps):
            break

        forest = spread_fire(
            forest, moisture, wind_speed, wind_direction
        )

        time.sleep(0.1)

# Keep track of the active simulation for each browser session.
active_simulations = {}


def run_controlled_simulation(density, moisture, wind_speed,
                              wind_direction, steps, seed,
                              request: gr.Request):
    session = request.session_hash
    control = {"action": None}
    active_simulations[session] = control
    frames = run_live_simulation(
        density, moisture, wind_speed, wind_direction, steps, seed
    )

    try:
        for forest_plot, graph_plot, results in frames:
            if control["action"] == "reset":
                yield None, None, ""
                return

            if control["action"] == "stop":
                results = results.replace("Status: Fire spreading...",
                                          "Status: Simulation stopped.")
                yield forest_plot, graph_plot, results
                return

            yield forest_plot, graph_plot, results

            # Stop normally instead of cancelling the Gradio generator.
            if control["action"] == "stop":
                results = results.replace("Status: Fire spreading...",
                                          "Status: Simulation stopped.")
                yield forest_plot, graph_plot, results
                return

            if control["action"] == "reset":
                yield None, None, ""
                return
    finally:
        frames.close()
        if active_simulations.get(session) is control:
            active_simulations.pop(session, None)


def stop_simulation(request: gr.Request):
    control = active_simulations.get(request.session_hash)
    if control is not None and control["action"] != "reset":
        control["action"] = "stop"


def reset_simulation(request: gr.Request):
    control = active_simulations.get(request.session_hash)
    if control is not None:
        control["action"] = "reset"
    return 90, 10, 80, "East", 40, 42, None, None, ""


# Add a firebreak to the forest
def add_firebreak(forest, position, direction, width):
    size = len(forest)

    if direction == "Vertical":
        for row in range(size):
            for col in range(position, min(position + width, size)):
                forest[row][col] = 4

    elif direction == "Horizontal":
        for col in range(size):
            for row in range(position, min(position + width, size)):
                forest[row][col] = 4

    return forest


# Compare forests with and without a firebreak
def run_comparison(density, moisture, wind_speed,
                   wind_direction, position,
                   direction, width, seed):

    random.seed(int(seed))

    original = generate_forest(30, density)

    # Find available trees
    trees = []

    for row in range(30):
        for col in range(30):
            if original[row][col] == 1:
                trees.append((row, col))

    if not trees:
        raise gr.Error("The forest contains no trees.")

    row, col = min(
        trees,
        key=lambda p: abs(p[0] - 15) + abs(p[1] - 10)
    )

    forest1 = [r.copy() for r in original]
    forest2 = [r.copy() for r in original]

    initial_trees = len(trees)

    add_firebreak(
        forest2, int(position), direction, int(width)
    )

    if forest2[row][col] == 4:
        raise gr.Error(
            "The firebreak covers the ignition point. "
            "Choose another position."
        )

    removed = initial_trees - sum(
        r.count(1) for r in forest2
    )

    ignite_fire(forest1, row, col)
    ignite_fire(forest2, row, col)

    # Simulate without a firebreak
    random.seed(int(seed) + 1)

    for step in range(100):
        forest1 = spread_fire(
            forest1, moisture, wind_speed, wind_direction
        )

        if not any(2 in r for r in forest1):
            break

    # Simulate with a firebreak
    random.seed(int(seed) + 1)

    for step in range(100):
        forest2 = spread_fire(
            forest2, moisture, wind_speed, wind_direction
        )

        if not any(2 in r for r in forest2):
            break

    # Display both forests
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))

    draw_forest(axes[0], forest1, "Without Firebreak")
    draw_forest(axes[1], forest2, "With Firebreak")

    fig.tight_layout()
    plt.close(fig)

    # Calculate results
    stats1 = calculate_statistics(forest1)
    stats2 = calculate_statistics(forest2)

    additional_healthy = stats2[0] - stats1[0]

    results = f"""
WITHOUT FIREBREAK
Healthy trees: {stats1[0]}
Burning trees: {stats1[1]}
Burned trees: {stats1[2]}

WITH FIREBREAK
Healthy trees: {stats2[0]}
Burning trees: {stats2[1]}
Burned trees: {stats2[2]}

COMPARISON
Initial trees: {initial_trees}
Trees removed to create firebreak: {removed}
Additional healthy trees: {additional_healthy}
"""

    return fig, results

with gr.Blocks(title="Wildfire Lab") as demo:

    gr.Markdown("# 🔥 Wildfire Lab")

    gr.Markdown(
        "Explore how environmental conditions influence "
        "wildfire spread and investigate the effectiveness "
        "of forest protection strategies."
    )

    # TAB 1: WILDFIRE SIMULATOR
    with gr.Tab("Wildfire Simulator"):

        gr.Markdown(
            "Adjust the environmental conditions and "
            "watch the wildfire spread in real time."
        )

        with gr.Row():

            with gr.Column(scale=1):

                gr.Markdown("## Environmental Conditions")

                density = gr.Slider(
                    0, 100, value=90, step=1,
                    label="Forest Density (%)",
                    info="Percentage probability of a cell containing a tree."
                )

                moisture = gr.Slider(
                    0, 100, value=10, step=1,
                    label="Vegetation Moisture (%)",
                    info="Higher moisture reduces the chance of ignition."
                )

                wind_speed = gr.Slider(
                    0, 100, value=80, step=1,
                    label="Relative Wind Strength (%)",
                    info="Stronger winds increase downwind fire spread."
                )

                wind_direction = gr.Dropdown(
                    ["North", "South", "East", "West"],
                    value="East",
                    label="Wind Direction (towards)"
                )

                steps = gr.Slider(
                    1, 100, value=40, step=1,
                    label="Maximum Simulation Steps"
                )

                seed = gr.Slider(
                    0, 1000, value=42, step=1,
                    label="Random Seed",
                    info="Use the same seed to repeat an experiment."
                )

                run_button = gr.Button(
                    "Run Simulation", variant="primary"
                )

                with gr.Row():
                    stop_button = gr.Button("Stop")
                    reset_button = gr.Button("Reset")

            with gr.Column(scale=2):

                forest_output = gr.Plot(
                    label="Wildfire Visualization"
                )

                results_output = gr.Textbox(
                    label="Live Simulation Results",
                    lines=10,
                    interactive=False
                )

        graph_output = gr.Plot(
            label="Wildfire Statistics"
        )

        simulation_event = run_button.click(
            fn=run_controlled_simulation,
            inputs=[
                density, moisture, wind_speed,
                wind_direction, steps, seed
            ],
            outputs=[
                forest_output,
                graph_output,
                results_output
            ]
        )

        stop_button.click(
            fn=stop_simulation,
            inputs=[],
            outputs=[],
            queue=False,
            show_progress="hidden"
        )

        reset_button.click(
            fn=reset_simulation,
            inputs=[],
            outputs=[
                density, moisture, wind_speed,
                wind_direction, steps, seed,
                forest_output, graph_output,
                results_output
            ],
            queue=False
        )

    # TAB 2: FIREBREAK COMPARISON
    with gr.Tab("Firebreak Comparison"):

        gr.Markdown("## Investigate Firebreaks")

        gr.Markdown(
            "Compare two forests with identical starting "
            "conditions to explore the effect of adding "
            "a firebreak."
        )

        with gr.Row():

            with gr.Column(scale=1):

                comp_density = gr.Slider(
                    0, 100, value=90, step=1,
                    label="Forest Density (%)"
                )

                comp_moisture = gr.Slider(
                    0, 100, value=10, step=1,
                    label="Vegetation Moisture (%)"
                )

                comp_wind = gr.Slider(
                    0, 100, value=80, step=1,
                    label="Relative Wind Strength (%)"
                )

                comp_wind_direction = gr.Dropdown(
                    ["North", "South", "East", "West"],
                    value="East",
                    label="Wind Direction (towards)"
                )

                gr.Markdown("## Firebreak Settings")

                comp_position = gr.Slider(
                    0, 29, value=20, step=1,
                    label="Firebreak Position",
                    info="Row or column number on the 30 x 30 grid."
                )

                comp_direction = gr.Dropdown(
                    ["Vertical", "Horizontal"],
                    value="Vertical",
                    label="Firebreak Orientation"
                )

                comp_width = gr.Slider(
                    1, 5, value=1, step=1,
                    label="Firebreak Width (cells)"
                )

                comp_seed = gr.Slider(
                    0, 1000, value=42, step=1,
                    label="Random Seed"
                )

                comp_button = gr.Button(
                    "Compare Forests",
                    variant="primary"
                )

                comp_reset = gr.Button("Reset")

            with gr.Column(scale=2):

                comp_plot = gr.Plot(
                    label="Forest Comparison"
                )

                comp_results = gr.Textbox(
                    label="Comparison Results",
                    lines=15,
                    interactive=False
                )

        comparison_event = comp_button.click(
            fn=run_comparison,
            inputs=[
                comp_density,
                comp_moisture,
                comp_wind,
                comp_wind_direction,
                comp_position,
                comp_direction,
                comp_width,
                comp_seed
            ],
            outputs=[
                comp_plot,
                comp_results
            ]
        )

        comp_reset.click(
            fn=lambda: (
                90, 10, 80, "East", 20,
                "Vertical", 1, 42, None, ""
            ),
            inputs=[],
            outputs=[
                comp_density,
                comp_moisture,
                comp_wind,
                comp_wind_direction,
                comp_position,
                comp_direction,
                comp_width,
                comp_seed,
                comp_plot,
                comp_results
            ],
            cancels=[comparison_event],
            queue=False
        )

    gr.Markdown("---")

    with gr.Accordion("About the Simulation", open=False):

        gr.Markdown("""
        I created Wildfire Lab to explore how different
        environmental conditions affect the spread of wildfires.

        You can experiment with forest density, moisture,
        and wind to see how each factor changes the spread
        of a fire. You can also compare forests with and
        without firebreaks to see how many trees can be saved.

        The simulation is based on probabilities, so different
        forest layouts can produce different results.
        """)

    gr.Markdown("**CISC-121 | Queen's University**")

if __name__ == "__main__":
    print("Wildfire Lab - Stop fix v2")
    demo.queue(default_concurrency_limit=1).launch(show_error=True)

