# RoverLab | Autonomous LiDAR exploration

How much of an unfamiliar building can a mobile robot map with a 40 m travel budget?

## Demo

**[Download the interactive demo](https://github.com/Riyendo/RoverLab/raw/refs/heads/main/RoverLab.html)** and open the saved HTML file in a browser. Press **Run** to explore, or switch planners to compare routes.

![RoverLab scans warehouse aisles and reaches 100% free-space coverage after 66.5 metres](demo.gif)

*Accelerated warehouse run with the information-gain planner. Mint shows the travelled path and amber marks the planned route.*

## Run from source

Open **index.html** alongside **engine.js** in a modern browser. No installation or server required. The initial view is paused 9.5 m into a warehouse run. Press Reset for the first scan, then Step for one cell or Run for continuous motion. Turn off Reveal layout to see only what the robot knows.

## Results

Each deterministic run starts at cell (6, 6). Coverage is the fraction of all truly free grid cells observed as free. Distance counts translations through the final frontier, including travel after coverage first reaches 100%.

| Layout | Gain at 40 m | Nearest at 40 m | Gain total | Nearest total |
|---|---:|---:|---:|---:|
| Warehouse | 83.08% | 79.77% | 66.50 m | 58.75 m |
| Office | 75.12% | 71.28% | 93.50 m | 88.75 m |
| Switchbacks | 63.79% | 55.76% | 67.75 m | 75.25 m |

All six runs observed 100% of free cells without a footprint collision. Gain improved early coverage by 3.31 to 8.03 percentage points. Nearest saved 7.75 m in the warehouse and 4.75 m in the office. The gain estimate ignores occlusion, so a large unknown region behind a wall can attract the robot even when the next scan reveals little.

Run **node test.js** with Node.js 20+ to regenerate the CSV on stdout. Tests check adjacency, known free clearance before each move, actual footprint clearance, termination within a step budget, observed labels and coverage above 95%. Compare output with results.csv for exact regression checks.

## Method

1. Simulate 360 evenly spaced beams with a 3.75 m range. Traverse grid boundaries in distance order, marking free cells until the first occupied cell.
2. Search the known map with breadth-first search over four-connected motions. Every cell in the 0.75 × 0.75 m square footprint must be known free.
3. Consider reachable poses where an adjacent footprint touches unknown space. Nearest minimizes path length. Gain maximizes the unknown cell count in a 13 × 13 window divided by (10 + path length in cells). The offset reduces preference for tiny nearby frontiers.
4. Follow the selected shortest route, scanning every 25 cm. Replan at the destination. Stop when no other reachable frontier remains. This stopping rule can leave unseen pockets in new layouts.

The simulator uses perfect localization, static obstacles, ideal returns and an axis-aligned robot. There is no estimation of pose, wheel dynamics or braking. These results apply only to the bundled synthetic maps. Hardware operation would require independent safety controls and validation.

## Extend the experiment

Add obstacle rectangles [x, y, width, height] in engine.js, keeping the start clear. Add a corresponding selector option and test case. Mission JSON uses row-major indices y × 72 + x from the upper left. Map codes are 0 unknown, 1 free and 2 occupied. Track includes the start and current pose. Route contains remaining steps.
