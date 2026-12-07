# 🔥 Wildfire Lab

**CISC-121 | Queen's University**

## Demo Video

https://github.com/user-attachments/assets/a2896bef-d123-49cc-9a96-a8cd4cc222af

## Project Description

Wildfire Lab is a Python application that simulates how wildfires spread through a forest.

I chose this project because I was interested in seeing how different environmental conditions can affect the spread of a fire. Users can change the forest density, moisture, wind strength and wind direction and watch what happens to the forest.

I also added a firebreak comparison feature to see how much of a forest could be saved by placing a firebreak in different locations.

The simulation is a simplified representation of wildfires and is meant for educational purposes.

## Screenshots

### Wildfire Simulator
<img width="1685" height="1392" alt="1Screen121" src="https://github.com/user-attachments/assets/be65688f-adc6-4bb9-9b41-3f5d1ced6d56" />
### Firebreak Comparison
<img width="1735" height="1215" alt="2Screen121" src="https://github.com/user-attachments/assets/cbf5dd67-57a0-45ab-9a91-72e094ee9ded" />
## Features

- Randomly generated forests.
- Adjustable forest density, moisture and wind conditions.
- Live animation of the wildfire.
- Statistics showing how many trees are healthy, burning or burned.
- A graph showing how the fire spreads over time.
- Comparison of forests with and without firebreaks.
- Adjustable firebreak position, width and orientation.
- Random seeds to repeat simulations.
- Stop and reset buttons.

## Technologies Used

- Python
- Gradio
- Matplotlib
- Google Colab

## Installation and Running the Application

Make sure Python and pip are installed before running the application.

### Step 1: Clone the repository

```bash
git clone https://github.com/nyaman07/Wildfire-Lab.git
cd Wildfire-Lab
```

### Step 2: Install the required libraries

```bash
pip install -r requirements.txt
```

### Step 3: Run the application

```bash
python app.py
```

Open the link provided in the terminal to use the application.

### Running the tests

```bash
python test_wildfire.py
```

## Lessons Learned

One of the main things I learned from this project was how to represent a forest using a two-dimensional list. Each number represents a different state, such as a healthy tree, a burning tree or an empty space.

I also learned how to use probabilities in Python. Instead of having the fire spread to every neighbouring tree, I was able to change the chance of a tree catching fire depending on moisture and wind.

Another important part was making a copy of the forest before updating it. Without doing this, newly burning trees could spread the fire during the same time step.

Working with Gradio was also interesting because I was able to turn my Python code into an application that other people could interact with.

Testing made me consider situations that I might not have thought about at first, such as a forest with no trees or someone placing a firebreak directly over the starting point of the fire.

During testing, I noticed that pressing the Stop button caused an error instead of stopping the animation normally. This was something I only discovered when testing the actual interface. I fixed it by changing how the simulation stops so that the forest and graph remain visible.

### Test Cases

| Test Case | Expected Result | Final Status |
|---|---|---|
| 100% forest density | All cells contain trees | Pass |
| 0% forest density | Empty forest | Pass |
| Valid ignition point | Tree catches fire | Pass |
| Invalid ignition point | Forest remains unchanged | Pass |
| 100% moisture | Fire does not spread | Pass |
| Eastward wind | Higher chance of spreading east | Pass |
| Forest statistics | Correct values returned | Pass |
| Firebreak creation | Firebreak is placed correctly | Pass |
| Firebreak protection | Fire does not cross the firebreak | Pass |
| Maximum moisture simulation | Only the starting tree burns | Pass |

All 10 automated tests passed.

## Opportunities

There are a few things I would like to add if I had more time to work on this project:

- Different types of trees and vegetation.
- Different terrain and elevations.
- Firefighting options such as water drops.
- The possibility of fire spreading across firebreaks through airborne embers.
- Larger and more detailed forests.

These would make the simulation more realistic and give users more things to experiment with.

## Wins

My favourite part of the project was getting the live animation to work. Seeing the fire actually spread across the forest was much more satisfying than just looking at the final result.

I also enjoyed experimenting with different wind and moisture settings and seeing how much they changed the outcome.

I'm particularly happy with how the firebreak comparison turned out because it makes it easy to see the difference a firebreak can make.

Overall, this project was a fun way to apply what I learned in class to an environmental topic.

## Acknowledgements

- CISC-121 lecture slides.
- [Gradio Documentation](https://www.gradio.app/docs)
- [Matplotlib Documentation](https://matplotlib.org/stable/)
