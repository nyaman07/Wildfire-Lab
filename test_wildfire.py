import random
from app import (generate_forest, ignite_fire, fire_probability,
                 spread_fire, calculate_statistics, add_firebreak)

# Unit testing: forest generation
forest = generate_forest(10, 100)

assert len(forest) == 10
assert all(len(row) == 10 for row in forest)
assert all(cell == 1 for row in forest for cell in row)

print("Forest generation test passed.")


# Boundary testing: empty forest
forest = generate_forest(10, 0)

assert all(cell == 0 for row in forest for cell in row)

print("Empty forest test passed.")


# Unit testing: fire ignition
forest = generate_forest(10, 100)
ignite_fire(forest, 5, 5)

assert forest[5][5] == 2

print("Fire ignition test passed.")


# Negative testing: invalid ignition location
forest = generate_forest(10, 100)
ignite_fire(forest, -1, 20)

assert all(cell == 1 for row in forest for cell in row)

print("Invalid ignition test passed.")


# Boundary testing: maximum moisture
assert fire_probability(100, 80, "East", 0, 1) == 0

print("Maximum moisture test passed.")


# Unit testing: wind direction
east = fire_probability(10, 80, "East", 0, 1)
west = fire_probability(10, 80, "East", 0, -1)

assert east > west
assert 0 <= east <= 1

print("Wind direction test passed.")


# Unit testing: forest statistics
forest = [
    [1, 1],
    [2, 3]
]

assert calculate_statistics(forest) == (2, 1, 1, 25.0, 50.0)

print("Statistics test passed.")


# Unit testing: firebreak creation
forest = generate_forest(10, 100)
add_firebreak(forest, 5, "Vertical", 1)

assert all(row[5] == 4 for row in forest)

print("Firebreak creation test passed.")


# Integration testing: fire spread and firebreak
forest = generate_forest(10, 100)
add_firebreak(forest, 5, "Vertical", 1)
ignite_fire(forest, 5, 2)

random.seed(42)

for step in range(30):
    forest = spread_fire(forest, 0, 100, "East")

assert all(
    forest[row][col] == 1
    for row in range(10)
    for col in range(6, 10)
)

print("Firebreak protection test passed.")


# Integration testing: fire cannot spread at maximum moisture
forest = generate_forest(10, 100)
ignite_fire(forest, 5, 5)

forest = spread_fire(forest, 100, 100, "East")

healthy, burning, burned, destroyed, remaining = calculate_statistics(forest)

assert healthy == 99
assert burning == 0
assert burned == 1

print("Fire spread and moisture test passed.")

print("\nAll tests passed!")

