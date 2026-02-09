from enum import Enum
from typing import List, Dict, Optional
from pydantic import BaseModel, model_validator


class ParserException(Exception):
    """
    Exception raised for errors during parsing.

    Attributes:
        message (str | None): Explanation of the error.
    """
    def __init__(self, message: Optional[str] = None) -> None:
        super().__init__(message)


class Zones(Enum):
    """
    Enumeration of different zone types for hubs.

    Attributes:
        normal (int): Normal zone with standard cost.
        priority (int): Priority zone with standard cost but higher priority.
        restricted (int): Restricted zone with higher cost.
        blocked (int): Blocked zone with infinite cost.
    """
    normal = 1
    priority = 2
    restricted = 3
    blocked = 4

    @property
    def cost(self) -> float:
        """
        Returns the cost associated with the zone.

        Returns:
            float: The movement cost for the zone.
        """
        if self == Zones.normal:
            return 1.0
        if self == Zones.priority:
            return 1.0
        if self == Zones.restricted:
            return 2.0
        if self == Zones.blocked:
            return float("inf")
        return 1.0


class Hub(BaseModel):
    """
    Represents a hub in the map.

    Attributes:
        name (str): The name of the hub.
        x (int): The x-coordinate of the hub.
        y (int): The y-coordinate of the hub.
        zone (Zones): The zone type of the hub.
        max_drones (int): The maximum capacity of the hub.
        color (str | None): The display color of the hub.
    """
    name: str
    x: int
    y: int
    zone: Zones = Zones.normal
    max_drones: int = 1
    color: Optional[str] = None

    @staticmethod
    def parse_hub(line: str) -> "Hub":
        """
        Parses a string line into a Hub object.

        Args:
            line (str): The line from the map file defining the hub.

        Returns:
            Hub: The parsed Hub object.

        Raises:
            ParserException: If the line format is invalid or metadata
            is incorrect.
        """
        elements = [e for e in line.strip().split(' ') if e]
        if len(elements) < 3:
            raise ParserException(f"Invalid hub line: '{line}'")
        name = elements[0]
        x = int(elements[1])
        y = int(elements[2])

        # defaults
        zone: Zones = Zones.normal
        max_drones: int = 1
        color: Optional[str] = None

        # parse metadata if present
        if len(elements) > 3:
            for i in range(3, len(elements)):
                if i == 0 and not elements[i].startswith('['):
                    raise ParserException(f"Invalid metadata: '{line}'")
                if i == len(elements) - 1 and not elements[i].endswith(']'):
                    raise ParserException(f"Invalid metadata: '{line}'")
                entry = elements[i].strip().strip('[]')
                keys = entry.split('=')
                if len(keys) != 2:
                    raise ParserException(f"Invalid metadata entry: '{entry}'")
                key_name = keys[0].strip()
                key_val = keys[1].strip()
                match key_name:
                    case "zone":
                        if key_val in Zones.__members__:
                            zone = Zones[key_val]
                        else:
                            raise ParserException(f"Invalid zone name: \
'{key_val}'")
                    case "max_drones":
                        v = int(key_val)
                        if v <= 0:
                            raise ParserException(
                                "Invalid number of drones: must be positive"
                            )
                        max_drones = v
                    case "color":
                        color = key_val
                    case _:
                        raise ParserException(f"Invalid metadata name: \
'{key_name}'")

        return Hub(
            name=name,
            x=x,
            y=y,
            zone=zone,
            max_drones=max_drones, color=color
        )

    @model_validator(mode="after")
    def validator(self) -> "Hub":
        """
        Validates the hub attributes after initialization.

        Returns:
            Hub: The validated Hub object.

        Raises:
            ParserException: If the hub name contains invalid characters.
        """
        if '-' in self.name or ' ' in self.name:
            raise ParserException(f"Invalid hub name: '{self.name}'")
        return self


class Connection(BaseModel):
    """
    Represents a connection between two hubs.

    Attributes:
        hub1 (int): The index of the first hub.
        hub2 (int): The index of the second hub.
        max_link_capacity (int): The maximum capacity of the link.
    """
    hub1: int
    hub2: int
    max_link_capacity: int = 1

    @staticmethod
    def parse_connection(map: "Map", line: str) -> "Connection":
        """
        Parses a string line into a Connection object.

        Args:
            map (Map): The map object containing existing hubs.
            line (str): The line from the map file defining the connection.

        Returns:
            Connection: The parsed Connection object.

        Raises:
            ParserException: If the connection definition is invalid or hubs
            are not found.
        """
        elements = [e for e in line.strip().split(' ') if e]
        if len(elements) < 1:
            raise ParserException("Invalid connection definition")
        hubs = elements[0]
        if hubs.count('-') != 1:
            raise ParserException(f"Invalid connection name: '{hubs}'")
        hub1_name, hub2_name = hubs.split('-')
        hubs_ids: Dict[str, int] = {hub.name: id for id, hub in
                                    map.hubs.items()}

        args: Dict[str, int] = {}
        if len(elements) > 1:
            for i in range(1, len(elements)):
                entry = elements[i].strip().strip('[]')
                if not entry:
                    continue
                key_val = [e.strip() for e in entry.split('=')]
                if len(key_val) == 2 and key_val[0] == "max_link_capacity":
                    v = int(key_val[1])
                    if v <= 0:
                        raise ParserException("max_link_capacity must be >0")
                    args[key_val[0]] = v
                else:
                    raise ParserException(f"Unknown metadata: '{entry}'")

        # Check for duplicates
        for conn in map.connections:
            if ({conn.hub1, conn.hub2} == {hubs_ids[hub1_name],
                                           hubs_ids[hub2_name]}):
                raise ParserException(f"Duplicated connection: \
{hub1_name}->{hub2_name}")

        return Connection(
            hub1=hubs_ids[hub1_name],
            hub2=hubs_ids[hub2_name],
            **args
        )


class Drone(BaseModel):
    """
    Represents a drone in the simulation.

    Attributes:
        turns (int): The number of turns the drone has been active.
        current_hub (int): The index of the hub the drone is currently at.
    """
    turns: int = 0
    current_hub: int = -1


class Map(BaseModel):
    """
    Represents the entire map including drones, hubs, and connections.

    Attributes:
        drones (List[Drone]): List of drones in the map.
        start_hub (int): Index of the start hub.
        end_hub (int): Index of the end hub.
        hubs (Dict[int, Hub]): Dictionary of hubs indexed by their ID.
        connections (List[Connection]): List of connections between hubs.
        adjacency_matrix (List[List[bool]]): Adjacency matrix for quick lookup.
    """
    drones: List[Drone] = []
    start_hub: int = -1
    end_hub: int = -1
    hubs: Dict[int, Hub] = {}
    connections: List[Connection] = []
    adjacency_matrix: List[List[bool]] = []

    def build_matrix(self) -> None:
        """
        Builds the adjacency matrix from the list of connections.
        """
        nb_hubs = len(self.hubs)
        self.adjacency_matrix = [[False] * nb_hubs for _ in range(nb_hubs)]
        for connection in self.connections:
            self.adjacency_matrix[connection.hub1][connection.hub2] = True
            self.adjacency_matrix[connection.hub2][connection.hub1] = True


def parser(file_name: str) -> Map:
    """
    Parses a map file and returns a Map object.

    Args:
        file_name (str): The path to the map file.

    Returns:
        Map: The parsed Map object.

    Raises:
        ParserException: If the file content is invalid or cannot be parsed.
    """
    try:
        output_map = Map(drones=[], start_hub=-1, end_hub=-1)
        nb_line = 0
        first_line = True
        with open(file_name, 'r') as f:
            lines = f.readlines()
            hub_idx = 0
            for line in lines:
                nb_line += 1
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, value = [e.strip() for e in line.split(":", 1)]
                if first_line and key != "nb_drones":
                    raise ParserException("First line must be nb_drones")
                match key:
                    case "nb_drones" if first_line:
                        v = int(value)
                        if v <= 0:
                            raise ParserException("Number of drones must be \
a positive integer")
                        output_map.drones = [Drone() for _ in range(v)]
                        first_line = False
                    case "start_hub" | "end_hub" | "hub":
                        new_hub = Hub.parse_hub(value)
                        if new_hub.name in [h.name for h
                                            in output_map.hubs.values()]:
                            raise ParserException(f"Duplicate hub name: \
{new_hub.name}")
                        output_map.hubs[hub_idx] = new_hub
                        if key == "start_hub":
                            if output_map.start_hub != -1:
                                raise ParserException("Start already set")
                            output_map.start_hub = hub_idx
                        elif key == "end_hub":
                            if output_map.end_hub != -1:
                                raise ParserException("End already set")
                            output_map.end_hub = hub_idx
                        hub_idx += 1
                    case "connection":
                        output_map.connections.append(
                            Connection.parse_connection(output_map, value)
                        )
                    case _:
                        raise ParserException(f"Unknown key: '{key}'")

        if output_map.start_hub == -1 or output_map.end_hub == -1:
            raise ParserException("No start or end hub defined")
        for drone in output_map.drones:
            drone.current_hub = output_map.start_hub
        output_map.build_matrix()
        return output_map
    except Exception as e:
        raise ParserException(f"Could not parse file '{file_name}' \
at line {nb_line}: {e}")
