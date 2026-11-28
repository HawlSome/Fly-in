*This project has been created as part of the 42 curriculum by varandri.*
 
# Fly-in
 
## Description
 
**Fly-in** routes a fleet of drones from a single start zone to a single end zone through a network of connected zones, in as few simulation turns as possible.
 
The network is read from a map file. Each zone has a type that changes its movement cost, and capacity limits apply to both zones (`max_drones`) and connections (`max_link_capacity`).
 
| Zone type    | Cost to enter | Notes                                   |
|--------------|---------------|-----------------------------------------|
| `normal`     | 1 turn        | Default                                 |
| `priority`   | 1 turn        | Preferred by the pathfinder on ties     |
| `restricted` | 2 turns       | The drone is "in flight" on the link    |
| `blocked`    | -             | Cannot be entered                       |
 
The project contains:
 
- an interactive **map selector** (terminal menu),
- a strict **parser** with validation,
- a **pathfinder** (time-aware Dijkstra) and a **simulator** that schedules every drone,
- a **terminal output** in the format required by the subject,
- a **graphical visualizer** (raylib) that animates the simulation.
 
## Instructions
 
### Requirements
 
- Python **3.11+**
- A desktop environment with a display (the visualizer opens a window)
- Python packages: `pydantic`, `pillow`, `screeninfo`, `raylib` (provides `pyray`), `InquirerPy`, `pyfiglet`, `rich`
### Makefile rules
 
| Rule          | Description                                                          |
|---------------|----------------------------------------------------------------------|
| `make install`| Install the dependencies                                             |
| `make run`    | Run `main.py`                                                        |
| `make debug`  | Run `main.py` under `pdb`                                            |
| `make clean`  | Remove `__pycache__`, `.mypy_cache`, ...                             |
| `make lint`   | `flake8 .` and `mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs` |
| `make lint-strict` | `flake8 .` and `mypy . --strict`                                |
 
### Running
 
```bash
make run (run `install` automatically)
```
 
The program looks for maps in a `maps/` directory with strictly this structure:
 
```
maps/
├── level_name_x/
│   ├── map_file
│   └── ...
├── level_name_y/
│   └── ...
└── level_name_z/
    └── ...
```
 
Each sub-directory is a **level**. At launch you pick a level, then a map, with the arrow keys and Enter (`back` and `exit` entries are available). The simulation is then computed, printed in the terminal, and displayed in a window.
 
### Map format
 
```
nb_drones: 5
 
start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: obstacleX 5 5 [zone=blocked color=gray]
 
connection: hub-roof1
connection: hub-corridorA
connection: corridorA-goal [max_link_capacity=2]
```
 
- The first non-comment line must be `nb_drones: <positive integer>` (1 to 1000 are accepted).
- Exactly one `start_hub` and one `end_hub`.
- Zone names are unique and contain no dashes or spaces; coordinates are unique integers.
- Metadata is optional: `zone`, `color`, `max_drones` for zones, `max_link_capacity` for connections. Unknown keys are rejected.
- A connection links two previously defined zones and cannot be declared twice (`a-b` and `b-a` are duplicates).
- `max_drones` on the start and end zones is ignored (unlimited).
- `#` starts a comment.
Invalid maps stop the program with an explicit error message.
 
### Visualizer controls
 
| Key                  | Action                         |
|----------------------|--------------------------------|
| `SPACE`              | Pause / resume the simulation  |
| `N`                  | Play the next turn only        |
| `CTRL + R`           | Reset the simulation           |
| Arrow keys           | Move the camera                |
| `CTRL` + `+` / `-`   | Zoom in / out                  |
| `R`                  | Reset the camera               |
| `ESC`                | Exit                           |
 
## Example
 
### Input (`maps/easy/linear.txt`)
 
```
nb_drones: 2
 
start_hub: start 0 0 [color=green]
hub: a 1 0 [color=blue]
end_hub: goal 2 0 [color=yellow]
 
connection: start-a
connection: a-goal
```
 
### Expected output
 
One line per turn, each movement as `D<ID>-<zone>` (or `D<ID>-<zone1>-<zone2>` for a drone in flight toward a restricted zone). Drones that do not move are omitted.
 
```
D1-a
D1-goal D2-a
D2-goal
```
 
Here `a` can hold one drone at a time, so D2 leaves the start one turn after D1. The total is 3 turns.
 
## Algorithm and implementation strategy
 
### Overview
 
The scheduler is a **sequential, time-aware shortest-path search** (a form of prioritized planning / cooperative pathfinding):
 
1. Drone 1 gets the best path found by Dijkstra on the empty network.
2. Each following drone looks for the best path *given the reservations already made* by the previous drones, then books its own.
3. A drone that cannot leave immediately **waits in the start zone** (which has unlimited capacity) and retries one turn later.
### Pathfinder (`pathfinder.py`)
 
- Dijkstra with a binary heap (`heapq`), written from scratch.
- Edge cost = movement cost of the destination zone (1 for normal/priority, 2 for restricted). Blocked zones are skipped.
- **Priority zones:** the heap key is `(cost, -priority_count)`, so between two paths of equal cost, the one crossing more `priority` zones wins.
- **Capacity awareness:** before relaxing an edge, the pathfinder asks a dummy drone to simulate the move at the *real* turn it would happen (`turn + cost_so_far`) in `check_mode`. If the target zone or the link is already full at that turn, the edge is ignored.
- The path is rebuilt from the relaxation table (`__retrace_path`).
### Reservations (`classes.py`)
 
`Hub` and `Drone` carry the occupancy data:
 
- `Hub.hub_track[turn]` = number of drones that will be in this zone at `turn`.
- `Hub.link_track[neighbor][turn]` = number of drones using the link at `turn`.
- `Drone.move(...)` checks both against `max_drones` and `max_link_capacity`, raising `CapacityError` on overflow. With `check_mode=True` it only checks; otherwise it books the move.
- A move into a restricted zone books the link for **2 turns** and the drone cannot stop in the middle, matching the "must arrive on the next turn" rule.
### Simulation (`simulation.py`)
 
For every drone after the first:
 
1. Start from the latest departure turn used so far.
2. Compute a path for that departure turn and test it in `check_mode`.
3. If it does not fit, delay the departure by one turn and retry.
4. Among the candidates, keep the departure that minimizes `path_cost + departure_turn`.
5. Commit the move (book the reservations) and record the `(zone, turn)` positions.
Restricted moves are recorded as an extra `zone1-zone2` position on the turn the drone is on the link.
 
Finally, `track_drones_move()` groups all positions by turn and prints them in the output format. The turn table is also handed to the visualizer.
 
### Parsing (`parser.py`, `map_selector.py`)
 
- `MapSelector` lists levels and maps and shows the menu (InquirerPy, rich, pyfiglet).
- `MapDict` cleans comments, validates each line with regular expressions, and detects duplicates (hub names, coordinates, start/end).
- `MainParser` builds validated pydantic `Hub`, `HubMetadata`, `ConnectionMetadata` and `Drone` objects and wires the bidirectional connections.
### Complexity and memory
 
Let `V` be the number of zones, `E` the number of connections, `D` the number of drones, `P`the length of the path and `S` the number of edges out of the start_hub.
 
- One Dijkstra run: `O((V + E) log V)` (each edge relaxation also does an `O(cost)` capacity check).
- Whole simulation: roughly `O(D · (3S) · (V + E) log V)`.
- Memory: `O(V + E)` for the graph plus `O(D · P)` for the reservation tables and recorded moves.
- Paths are **recomputed** for each drone (they depend on previous reservations), not cached.
### Limitations
 
- The search is greedy: drones are planned in ID order, so the result is good but not guaranteed optimal.
- A drone can only wait in the start zone; it never waits mid-route. A path that would need a wait in the middle is replaced by a later departure.
## Visual representation
 
The visualizer is a raylib window that renders the network and animates the drones turn by turn.
 
- **Hubs** are circles whose outline uses the `color` metadata of the zone (a lighter shade of it); the zone name is drawn under each hub.
- **Connections** are drawn as lines between hubs.
- **Drones** are labelled dots (`D1`, `D2`, ...) that glide smoothly from one zone to the next. For a restricted zone, the drone first goes to the **middle of the connection**, then to the destination, so the 2-turn cost is visible.
- **Turn counter** (`TURN : n / total`) shows progress and the total number of turns.
- **Controls panel** is always displayed in the top-left corner.
- **Step-by-step mode** (`N`), pause (`SPACE`), reset, camera movement and zoom let you inspect congestion points and verify capacity rules visually.
- Coordinates are scaled to the screen size, and the Y axis is flipped so the map looks like the usual math orientation.
## Resources
 
### References
- *[InquererPy](https://pypi.org/project/inquirer/)* — brief documentation of the usage of InquererPy
- *[regex W3School](https://www.w3schools.com/python/python_regex.asp)* — regex documentation
- *[dijkstra](https://www.w3schools.com/dsa/dsa_algo_graphs_dijkstra.php)* — Dijkstra Algorithm explanation
- *[raylib tutorial](https://www.youtube.com/watch?v=UoAsDlUwjy0)* — raylib video tutorial
- *[raylib](https://www.raylib.com/)* — raylib documentation and examples

### Use of AI

- **Documentation:** Helped with the writing of the README.md and the Docstrings.
- **Parser test:** Helped withe writting map with edge case syntax to test the parser of the program.
- **Logic test:** Helped with the testing of some core logics(chosing the best path, capacity of hubs, possible collision of drones)
 
