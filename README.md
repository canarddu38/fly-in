# Fly-In

*This project has been created as part of the 42 curriculum by julcleme.*

## Description
This project is a drone organization and scheduling system. Its goal is to navigate `n` drones efficiently from a `start_hub` to an `end_hub` through a graph of interconnected hubs, each with its own capacity and constraints.  

The system uses **Dijkstra's algorithm** to compute the optimal routes for drones, and a **Round-Robin scheduling strategy** to coordinate drone movements and minimize the total number of turns, even under restricted and priority zones.  

It is designed to handle complex maps, including bottlenecks, restricted areas, and priority paths, while respecting hub capacities and link capacities.

## Instructions
### Installation
```bash
make install
```

### Execution
> [!NOTE]  
> Note that there is a list of 10 maps available in `maps/` directory
```bash
python3 src/main.py path/to/map.txt
```

### Configuration
Sample configuration file:
```
# This is a comment
nb_drones: 3

start_hub: start 0 0 [color=green max_drones=2]
hub: loop_a 1 0 [zone=restricted color=orange]
hub: loop_b 2 0 [zone=restricted color=orange]
hub: loop_c 2 1 [zone=restricted color=orange]
hub: loop_d 1 1 [zone=restricted color=orange]
hub: exit_point 3 0 [color=blue]
end_hub: goal 4 0 [color=red max_drones=6]

connection: start-loop_a
connection: loop_a-loop_b
connection: loop_b-loop_c
connection: loop_c-loop_d
connection: loop_d-loop_a
connection: loop_b-exit_point
connection: exit_point-goal
```

## Algorithm Used
We used `dijkstra` algorithm since it is efficient and easy to implement in python. Its graph theory was very simple to represent using an adjency matrix to record the distances of each node of the graph.
This algorithm works by starting at `start_hub` point and foreach neighbor node, it will calculate the sum of distances and continue from the node where the cumulative distance is the lowest and which has never been visited yet.
It uses a BFS search to scan each neighbor's neighbors and this until the end.
This algorithm has a `O(n) = n * log(n)` complexity.

The global optimisation is the scheduling using Round-Robin algorithm to optimise the oder of movement of drones to minimuse the number of turns required to complete the challenger map.
Round Robin
![round robin](https://upload.wikimedia.org/wikipedia/commons/7/76/Round_Robin_Schedule_Example.jpg)

## Visualisation of the Graph
This project features a graph viewer. It can display up to `17 colors`. Each hub's connections are displayed using box drawing characters to represent the links between the hubs.
### Colors
- <span style="display:inline-block;width:12px;height:12px;background: black; border:1px solid #000"></span> black
- <span style="display:inline-block;width:12px;height:12px;background: brown; border:1px solid #000"></span> brown
- <span style="display:inline-block;width:12px;height:12px;background: maroon; border:1px solid #000"></span> maroon
- <span style="display:inline-block;width:12px;height:12px;background: darkred; border:1px solid #000"></span> darkred
- <span style="display:inline-block;width:12px;height:12px;background: crimson; border:1px solid #000"></span> crimson
- <span style="display:inline-block;width:12px;height:12px;background: red; border:1px solid #000"></span> red
- <span style="display:inline-block;width:12px;height:12px;background: orange; border:1px solid #000"></span> orange
- <span style="display:inline-block;width:12px;height:12px;background: gold; border:1px solid #000"></span> gold
- <span style="display:inline-block;width:12px;height:12px;background: yellow; border:1px solid #000"></span> yellow
- <span style="display:inline-block;width:12px;height:12px;background: lime; border:1px solid #000"></span> lime
- <span style="display:inline-block;width:12px;height:12px;background: green; border:1px solid #000"></span> green
- <span style="display:inline-block;width:12px;height:12px;background: cyan; border:1px solid #000"></span> cyan
- <span style="display:inline-block;width:12px;height:12px;background: blue; border:1px solid #000"></span> blue
- <span style="display:inline-block;width:12px;height:12px;background: purple; border:1px solid #000"></span> purple
- <span style="display:inline-block;width:12px;height:12px;background: violet; border:1px solid #000"></span> violet
- <span style="display:inline-block;width:12px;height:12px;background: magenta; border:1px solid #000"></span> magenta
- <span style="display:inline-block;width:12px;height:12px;background: pink; border:1px solid #000"></span> rainbow

### Visual Format
Colored nodes, white lines representing the connections and special characters that represents the drones.
Each node has its number of drone under of it.
![challenge map](image.png)

### Each available zone:
- <p><strong>Zones.normal</strong> (cost: 1.0) => <span style="width: 15px; background: lime">⠀⠀⠀</span></p>
- <p><strong>Zones.priority</strong> (cost: 1.0) => <span style="width: 15px; color: black; background: magenta">▶▶▶</span></p>
- <p><strong>Zones.restricted</strong> (cost: 2.0) => <span style="width: 15px; color: black; background: orange">╱╱╱</span></p>
- <p><strong>Zones.blocked</strong> (cost: ∞) => <span style="width: 15px; color: black; background: crimson">▞▞▞</span></p>

The visual representation enhances user experience by showing:
1. Drone positions in real-time.
2. Congestion at hubs and links.
3. Differentiation of restricted and priority zones, helping plan routes interactively.

## Implementation Strategy

- The system models hubs and links as nodes and edges in a graph.
- Each drone has a `current_hub`, `moving_to`, and `arrival_turn` to track its status.
- A global Round-Robin scheduler decides which drone moves first when multiple drones compete for the same hub or link.
- Dijkstra’s algorithm is used to compute optimal paths dynamically at each turn.
- The simulation iteratively updates drone positions, respecting capacities and restricted zone delays.
- Output is logged per turn and also visualized using the graph viewer.

## Resources
- [snlpdo.fr](https://snlpdo.fr/), the website we used to work on last year in NSI classes. It helped me about the `dijkstra algorithm`
- [chatgpt.com](https://chatgpt.com) for the explaination of the subject and the ideas of possible improvements on my algorithm
- [wikiepedia.com](https://fr.wikipedia.org/wiki/Algorithme_de_Dijkstra#Pr%C3%A9sentation_sous_forme_de_tableau) for the visualisation of the adgency matrix method