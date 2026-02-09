import sys
from collections import defaultdict
from parser import parser, ParserException, Zones
from visual import draw_graph
from dijkstra import get_shortest_path


def main() -> None:
    """
    Main function to run the drone simulation.

    This function parses the map file provided as a command-line argument,
    initializes the simulation state, and runs the simulation loop until all
    drones reach the end hub. It handles drone movement, collision avoidance,
    and visualization of the simulation.

    Raises:
        ParserException: If the command-line arguments are incorrect or the
        map file is invalid.
    """
    if len(sys.argv) != 2:
        raise ParserException(f"Usage: python3 {sys.argv[0]} path/to/map.txt")
    new_map = parser(sys.argv[1])
    n = len(new_map.drones)

    finished = [False] * n
    moving_to: list[int] = [-1] * n
    arrival = [0] * n
    in_connection: list[int] = [-1] * n

    current_turn = 0
    output = []
    canvas = None

    def dist_to_end() -> dict[int, float]:
        """
        Calculates the shortest distance from each hub to the end hub.

        Returns:
            dict[int, float]: A dictionary mapping hub indices to their
            distance to the end hub.
        """
        d: dict[int, float] = {}
        for hub in new_map.hubs:
            paths = get_shortest_path(new_map, hub)
            if paths:
                d[hub] = paths[0][1]
            else:
                d[hub] = float("inf")
        return d

    while not all(finished):
        line = []

        link_occ: dict[tuple[int, int], int] = defaultdict(int)
        hub_occ: dict[int, int] = defaultdict(int)
        for i, d in enumerate(new_map.drones):
            if finished[i]:
                continue
            if moving_to[i] == -1 and in_connection[i] == -1:
                hub_occ[d.current_hub] += 1
            elif moving_to[i] != -1:
                link_occ[(d.current_hub, moving_to[i])] += 1

        # move scheduled drones
        for i, d in enumerate(new_map.drones):
            if moving_to[i] != -1 and current_turn >= arrival[i]:
                if in_connection[i] != -1:
                    d.current_hub = in_connection[i]
                    in_connection[i] = -1
                    moving_to[i] = -1
                    line.append(f"D{i+1}-{new_map.hubs[d.current_hub].name}")
                    hub_occ[d.current_hub] += 1  # now drone occupies the hub
                    if d.current_hub == new_map.end_hub:
                        finished[i] = True
                else:
                    d.current_hub = moving_to[i]
                    moving_to[i] = -1
                    line.append(f"D{i+1}-{new_map.hubs[d.current_hub].name}")
                    if d.current_hub == new_map.end_hub:
                        finished[i] = True

        if all(finished):
            output.append(" ".join(line))
            break

        dist = dist_to_end()

        link_occ = defaultdict(int)
        hub_occ = defaultdict(int)

        for i, d in enumerate(new_map.drones):
            if finished[i]:
                continue
            if moving_to[i] == -1 and in_connection[i] == -1:
                hub_occ[d.current_hub] += 1
            elif moving_to[i] != -1:
                link_occ[(d.current_hub, moving_to[i])] += 1

        # active drones
        active = sorted(
            [i for i in range(n) if not finished[i]
             and moving_to[i] == -1
             and in_connection[i] == -1],
            key=lambda i: dist[new_map.drones[i].current_hub]
        )

        for i in active:
            d = new_map.drones[i]

            paths = get_shortest_path(new_map, d.current_hub)
            if not paths:
                continue

            # use round robin
            chosen_path, _ = paths[i % len(paths)]
            if len(chosen_path) < 2:
                continue

            dest_hub = chosen_path[1]  # get next hub
            hub = new_map.hubs[dest_hub]

            cap = 1
            for c in new_map.connections:
                if {c.hub1, c.hub2} == {d.current_hub, dest_hub}:
                    cap = c.max_link_capacity
                    break

            if link_occ[(d.current_hub, dest_hub)] >= cap:
                continue

            if hub.zone != Zones.restricted:
                if hub_occ[dest_hub] >= hub.max_drones and \
                        dest_hub not in [new_map.start_hub, new_map.end_hub]:
                    continue
            else:
                if hub_occ[dest_hub] >= hub.max_drones:
                    continue  # wait

            link_occ[(d.current_hub, dest_hub)] += 1
            hub_occ[d.current_hub] -= 1

            if hub.zone == Zones.restricted:
                in_connection[i] = dest_hub
                arrival[i] = current_turn + 2
            else:
                arrival[i] = current_turn + 1
                hub_occ[dest_hub] += 1

            moving_to[i] = dest_hub

            if hub.zone == Zones.restricted:
                line.append(
                    f"D{i+1}-{new_map.hubs[d.current_hub].name}->{hub.name}"
                )

        canvas = draw_graph(new_map, canvas)
        output.append(" ".join(line))
        current_turn += 1
        input("...")

    canvas = draw_graph(new_map, canvas)
    print(f"Finished in {current_turn} turns")
    with open("output.txt", "w") as f:
        f.write("\n".join(line for line in output if line.strip()))


if __name__ == "__main__":
    try:
        main()
    except ParserException as e:
        print("\033[31mERROR\033[0m:", e, file=sys.stderr)
