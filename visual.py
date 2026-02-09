from parser import Hub, Map, Zones, Drone


class Directions():
    """
    Constants for direction indices.
    """
    top: int = 0
    left: int = 1
    right: int = 2
    bottom: int = 3


def character_atoi(nb: int) -> str:
    """
    Converts an integer to a string representation using custom character
    glyphs.

    Args:
        nb (int): The integer to convert.

    Returns:
        str: The string representation of the integer.
    """
    chars = "🯰🯱🯲🯳🯴🯵🯶🯷🯸🯹"
    output = ""
    if nb > 999:
        return "+🯹🯹🯹"
    if nb == 0:
        output = "🯰"
    while nb > 0:
        output = chars[nb % 10] + output
        nb //= 10
    while len(output) < 4:
        output = ' '+output
    return output


def get_hub_design(opened_directions: list[bool], character: str) -> list[str]:
    """
    Generates the visual design for a hub based on opened directions.

    Args:
        opened_directions (list[bool]): A list indicating which directions are
        open.
        character (str): The character to use for drawing the hub.

    Returns:
        list[str]: A list of strings representing the hub's visual design.
    """
    hub = []
    cx = HUB_W / 2
    cy = HUB_H / 2
    radius_x = HUB_W / 2
    radius_y = HUB_H / 2

    for y in range(HUB_W):
        line = ""
        for x in range(HUB_W):
            dx = (x - cx + 0.5) / radius_x
            dy = (y - cy + 0.5) / radius_y
            if dx*dx + dy*dy <= 1.0:
                line += character
            else:
                line += " "
        hub.append(line)
    return hub


HUB_W = 9
HUB_H = HUB_W - 4
HUB_X_SPACING = HUB_W + 3
HUB_Y_SPACING = HUB_H + 2


def make_canvas(w: int, h: int) -> list[list[str]]:
    """
    Creates a new empty canvas.

    Args:
        w (int): The width of the canvas.
        h (int): The height of the canvas.

    Returns:
        list[list[str]]: A 2D list representing the canvas filled with spaces.
    """
    return [[" " for _ in range(w)] for _ in range(h)]


def print_canvas(canvas: list[list[str]]) -> None:
    """
    Prints the canvas to the standard output.

    Args:
        canvas (list[list[str]]): The canvas to print.
    """
    for row in canvas:
        print("".join(row))


def get_color(hub: Hub,
              force_fg: (int | None) = None,
              force_bg: (int | None) = None) -> str:
    """
    Retrieves the ANSI color code for a hub.

    Args:
        hub (Hub): The hub to get the color for.
        force_fg (int | None): Optional forced foreground color code.
        force_bg (int | None): Optional forced background color code.

    Returns:
        str: The ANSI color string.
    """
    name = hub.color.strip().lower() if hub.color else ""

    COLORS = {
        "black":   (250, 236),
        "red":     (255, 210),
        "green":   (255, 151),
        "yellow":  (235, 229),
        "blue":    (255, 153),
        "magenta": (255, 218),
        "cyan":    (235, 195),
        "purple":  (255, 183),
        "brown":   (255, 180),
        "orange":  (235, 216),
        "maroon":  (255, 174),
        "gold":    (235, 223),
        "darkred": (255, 167),
        "violet":  (235, 189),
        "crimson": (255, 203),
        "rainbow": (255, 213),
        "lime":    (235, 154),
    }

    fg, bg = COLORS.get(name, (39, 107))

    if force_fg is not None:
        fg = force_fg
    if force_bg is not None:
        bg = force_bg

    return f"\033[38;5;{fg};48;5;{bg}m"


def draw_hub(
        canvas: list[list[str]],
        map: Map,
        hub: Hub,
        hub_art: list[str],
        x: int,
        y: int,
        nb_drones: str
        ) -> None:
    """
    Draws a hub onto the canvas.

    Args:
        canvas (list[list[str]]): The canvas to draw on.
        map (Map): The map object.
        hub (Hub): The hub to draw.
        hub_art (list[str]): The visual design of the hub.
        x (int): The x-coordinate on the canvas.
        y (int): The y-coordinate on the canvas.
        nb_drones (str): The string representation of the number of drones
        at the hub.
    """
    for dy, line in enumerate(hub_art):
        for dx, ch in enumerate(line):
            if ch != " ":
                canvas[y + dy][x + dx] = get_color(hub)+ch+"\033[0m"
    # calc nb of drones
    for i in range(len(nb_drones)):
        canvas[y + HUB_H][x + 5 - i] = nb_drones[len(nb_drones) - i - 1]


def get_opened_directions(
            i: int,
            positions: list[list[int]],
            adj: list[list[bool]]
        ) -> list[bool]:
    """
    Determines which directions are open for a hub based on connections.

    Args:
        i (int): The index of the hub.
        positions (list[list[int]]): The positions of all hubs.
        adj (list[list[bool]]): The adjacency matrix of connections.

    Returns:
        list[bool]: A list of booleans indicating open directions
        (top, left, right, bottom).
    """
    opened = [False] * 4
    x, y = positions[i]

    for j, connected in enumerate(adj[i]):
        if not connected:
            continue

        x2, y2 = positions[j]
        if x2 == x and y2 == y - 1:
            opened[Directions.top] = True
        elif x2 == x + 1 and y2 == y:
            opened[Directions.right] = True
        elif x2 == x and y2 == y + 1:
            opened[Directions.bottom] = True
        elif x2 == x - 1 and y2 == y:
            opened[Directions.left] = True

    potential_scores = [0] * 4
    for j, pos2 in enumerate(positions):
        if j == i or adj[i][j]:
            continue  # already connected

        x2, y2 = pos2
        dx = x2 - x
        dy = y2 - y

        if abs(dx) >= abs(dy):
            if dx > 0:
                potential_scores[Directions.right] += 1
            elif dx < 0:
                potential_scores[Directions.left] += 1
        else:
            if dy > 0:
                potential_scores[Directions.bottom] += 1
            elif dy < 0:
                potential_scores[Directions.top] += 1

    for d in range(4):
        if not opened[d] and potential_scores[d] > 0:
            opened[d] = True

    return opened


def draw_paths(
        canvas: list[list[str]],
        positions: list[list[int]],
        adj: list[list[bool]],
        color: (str | None) = None
        ) -> None:
    """
    Draws the paths between connected hubs on the canvas.

    Args:
        canvas (list[list[str]]): The canvas to draw on.
        positions (list[list[int]]): The positions of all hubs.
        adj (list[list[bool]]): The adjacency matrix of connections.
        color (str | None): Optional ANSI color string for the paths.
    """
    color = "\033[0m" if color is None else "\033[35m"
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            if not adj[i][j]:
                continue

            x1, y1 = positions[i]
            x2, y2 = positions[j]

            cx1 = x1 * HUB_X_SPACING + HUB_W // 2
            cy1 = y1 * HUB_Y_SPACING + HUB_H // 2
            cx2 = x2 * HUB_X_SPACING + HUB_W // 2
            cy2 = y2 * HUB_Y_SPACING + HUB_H // 2

            dx = 1 if cx2 > cx1 else -1 if cx2 < cx1 else 0
            dy = 1 if cy2 > cy1 else -1 if cy2 < cy1 else 0

            def set_char(
                    canvas: list[list[str]],
                    x: int,
                    y: int,
                    char: str
                    ) -> None:
                if ('╱' in canvas[y][x] and '╲' in char) or\
                        ('╲' in canvas[y][x] and '╱' in char):
                    canvas[y][x] = color+canvas[y][x].replace('╲', '╳')\
                        .replace('╱', '╳')+"\033[0m"
                else:
                    canvas[y][x] = color+char+"\033[0m"

            x, y = cx1, cy1
            while (x != cx2 or y != cy2):
                if 0 <= y < len(canvas) and 0 <= x < len(canvas[0]):
                    if (dx == 1 and dy == -1) or (dx == -1 and dy == 1):
                        set_char(canvas, x, y, '╱')
                    elif (dx == 1 and dy == 1) or (dx == -1 and dy == -1):
                        set_char(canvas, x, y, '╲')
                    elif (dx == 1 or dx == -1) and dy == 0:
                        canvas[y][x] = color+'─'+"\033[0m"
                    elif dy == 1 or dy == -1:
                        canvas[y][x] = color+'│'+"\033[0m"
                    else:
                        canvas[y][x] = color+"─"+"\033[0m"
                if x == cx2:
                    dx = 0
                if y == cy2:
                    dy = 0
                x += dx
                y += dy


def draw_graph(
        map: Map,
        canvas: (list[list[str]] | None) = None
        ) -> list[list[str]]:
    """
    Draws the entire graph (map) including hubs, paths, and drones.

    Args:
        map (Map): The map object containing the simulation state.
        canvas (list[list[str]] | None): Optional existing canvas to draw on.
            If None, a new canvas is created.

    Returns:
        list[list[str]]: The updated canvas.
    """
    hub_positions = {
        hub.name: [hub.x, hub.y] for hub in map.hubs.values()
    }
    # parse pos to make the negative one before the other
    min_x = min(hub_positions.values(), key=lambda x: x[0])[0]
    min_y = min(hub_positions.values(), key=lambda y: y[1])[1]
    max_x = max(hub_positions.values(), key=lambda x: x[0])[0]
    max_y = max(hub_positions.values(), key=lambda y: y[1])[1]
    delta_x, delta_y = 0, 0
    if min_x < 0:
        delta_x = abs(min_x)
        for pos in hub_positions.values():
            pos[0] += delta_x
    if min_y < 0:
        delta_y = abs(min_y)
        for pos in hub_positions.values():
            pos[1] += delta_y

    # clear screen
    print("\033[H\033[2J\033[3J")

    # create the canvas
    if not canvas:
        canvas = make_canvas(
            max((abs(max_x - min_x) + 1) * (HUB_X_SPACING) + HUB_W,
                HUB_X_SPACING),
            max((abs(max_y - min_y) + 1) * (HUB_Y_SPACING) + HUB_H,
                HUB_Y_SPACING))

    positions = [hub_positions[hub.name] for hub in map.hubs.values()]

    draw_paths(canvas, positions, map.adjacency_matrix, None)

    for i, hub in enumerate(map.hubs.values()):
        opened = get_opened_directions(i, positions, map.adjacency_matrix)
        character = '⠀'
        if hub.zone == Zones.blocked:
            character = '▞'
        elif hub.zone == Zones.restricted:
            character = '╱'
        elif hub.zone == Zones.priority:
            character = '▶'
        nb_drones = len([drone for drone in map.drones
                         if drone.current_hub == i])
        hub_design = get_hub_design(opened, character)

        hx, hy = positions[i]
        draw_hub(
            canvas,
            map,
            hub,
            hub_design,
            hx * HUB_X_SPACING,
            hy * HUB_Y_SPACING,
            character_atoi(nb_drones)
        )
    for drone in map.drones:
        draw_drone(map, drone, (delta_x, delta_y), canvas)
    # display the canvas
    print_canvas(canvas)
    return canvas


def draw_drone(
        map: Map,
        drone: Drone,
        deltas: tuple[int, int],
        canvas: list[list[str]]
        ) -> None:
    """
    Draws a drone on the canvas.

    Args:
        map (Map): The map object.
        drone (Drone): The drone to draw.
        deltas (tuple[int, int]): A tuple containing x and y offsets
        for rendering.
        canvas (list[list[str]]): The canvas to draw on.
    """
    delta_x, delta_y = deltas

    onto_hub = map.hubs[drone.current_hub]

    cx = (onto_hub.x + delta_x) * HUB_X_SPACING + HUB_W // 2
    cy = (onto_hub.y + delta_y) * HUB_Y_SPACING + HUB_H // 2

    if not (0 <= cy < len(canvas) and 0 <= cx < len(canvas[0])):
        return

    color = get_color(onto_hub, force_fg=0)
    canvas[cy][cx] = f"{color}🙪\033[0m"
