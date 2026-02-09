"""
Dijkstra's algorithm implementation for pathfinding in the drone simulation.
"""
from parser import Map, Zones


def init_algo(n: int) -> tuple[list[float],
                               list[bool],
                               list[int]]:
    """
    Initializes the data structures for Dijkstra's algorithm.

    Args:
        n (int): The number of nodes in the graph.

    Returns:
        tuple[list[float], list[bool], list[int]]: A tuple containing
        initialized
            lists for distances, visited status, and parents.
    """
    return (
        [float('inf')] * n,   # distances
        [False] * n,          # visited
        [-1] * n              # parent
    )


def dijkstra(start: int, graph: list[list[float]]) -> tuple[list[float],
                                                            list[int]]:
    """
    Runs Dijkstra's algorithm on a graph represented by an adjacency matrix.

    Args:
        start (int): The index of the starting node.
        graph (list[list[float]]): The adjacency matrix representing the graph,
            where graph[u][v] is the weight of the edge from u to v.

    Returns:
        tuple[list[float], list[int]]: A tuple containing the list of shortest
            distances from the start node and the list of parent pointers.
    """
    n = len(graph)
    dist, visited, parent = init_algo(n)
    dist[start] = 0

    for _ in range(n):
        u = -1
        best = float('inf')
        for i in range(n):
            if not visited[i] and dist[i] < best:
                best = dist[i]
                u = i

        if u == -1:
            break

        visited[u] = True

        for v in range(n):
            w = graph[u][v]
            if w != float('inf') and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u

    return dist, parent


def get_shortest_path(map: Map, start_node: int,
                      blocked_links: (set[tuple[int, int]] | None) = None,
                      blocked_hubs: (set[int] | None) = None)\
                        -> list[tuple[list[int], float]]:
    """
    Finds the shortest paths from a start node to the end hub in the map.

    This function uses a modified Dijkstra's algorithm to account for hub
    zones,
    penalties, and blocked links/hubs. It returns a list of shortest paths,
    prioritizing paths with more priority zones.

    Args:
        map (Map): The map object containing hubs and connections.
        start_node (int): The index of the starting hub.
        blocked_links (set[tuple[int, int]] | None): A set of blocked links
        (hub1, hub2) to avoid.
        blocked_hubs (set[int] | None): A set of blocked hub indices to avoid.

    Returns:
        list[tuple[list[int], float]]: A list of tuples, where each tuple
        contains
            a path (list of hub indices) and its cost.
    """
    if blocked_links is None:
        blocked_links = set()
    if blocked_hubs is None:
        blocked_hubs = set()

    nodes = list(map.hubs.keys())
    idx = {n: i for i, n in enumerate(nodes)}
    n = len(nodes)

    dist = [float("inf")] * n
    parents: list[list[int]] = [[] for _ in range(n)]
    dist[idx[start_node]] = 0.0

    visited = [False] * n

    while True:
        u = -1
        best = float("inf")
        for i in range(n):
            if not visited[i] and dist[i] < best:
                best = dist[i]
                u = i

        if u == -1:
            break

        visited[u] = True
        uh = nodes[u]

        for c in map.connections:
            if c.hub1 == uh:
                v = c.hub2
            elif c.hub2 == uh:
                v = c.hub1
            else:
                continue

            if (uh, v) in blocked_links or v in blocked_hubs:
                continue

            parent_idx = idx[v]
            hub = map.hubs[v]

            move_cost = hub.zone.cost
            if hub.max_drones > 0:
                hub_penalty = 1.0 / hub.max_drones
            else:
                hub_penalty = 0.0
            link_penalty = 1.0 / c.max_link_capacity

            total_dist = dist[u] + move_cost + hub_penalty + link_penalty

            if total_dist < dist[parent_idx]:
                dist[parent_idx] = total_dist
                parents[parent_idx] = [u]
            elif total_dist == dist[parent_idx]:
                parents[parent_idx].append(u)

    def reconstruct(i: int) -> list[list[int]]:
        """
        Reconstructs all shortest paths from the start node to node i.

        Args:
            i (int): The target node index.

        Returns:
            list[list[int]]: A list of paths, where each path is a list of
            hub indices.
        """
        if i == idx[start_node]:
            return [[nodes[i]]]
        paths = []
        for p in parents[i]:
            for path in reconstruct(p):
                paths.append(path + [nodes[i]])
        return paths

    end_idx = idx[map.end_hub]
    if dist[end_idx] == float("inf"):
        return []

    paths = reconstruct(end_idx)

    # calc cost of each path
    formatted = []
    for path in paths:
        cost = 0.0
        for h1, h2 in zip(path[:-1], path[1:]):
            hub = map.hubs[h2]
            move_cost = hub.zone.cost
            link = next(c for c in map.connections
                        if {c.hub1, c.hub2} == {h1, h2})
            hub_penalty = 1.0 / hub.max_drones if hub.max_drones > 0 else 0.0
            link_penalty = 1.0 / link.max_link_capacity
            cost += move_cost + hub_penalty + link_penalty
        formatted.append((path, cost))

    if not formatted:
        return []

    min_cost = min(f[1] for f in formatted)
    min_paths = [p for p in formatted if abs(p[1] - min_cost) < 1e-9]

    def count_priority(path_orig: tuple[list[int], float]) -> int:
        """
        Counts the number of priority zones in a path.

        Args:
            path_orig (tuple[list[int], float]): A tuple containing the
            path and its cost.

        Returns:
            int: The number of priority hubs in the path.
        """
        path, _ = path_orig
        count = 0
        for h_idx in path:
            if map.hubs[h_idx].zone == Zones.priority:
                count += 1
        return count

    min_paths.sort(key=count_priority, reverse=True)

    return min_paths
