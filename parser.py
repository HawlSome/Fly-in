#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/11/26 20:22:33 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from pydantic import BaseModel, ConfigDict, PrivateAttr, ValidationError
from map_selector import MapSelector
from pathlib import Path
from typing import Any
from classes import Hub, HubMetadata, Drone
from enums import HubType
import re
from json import loads


class MapDict(BaseModel):
    """A Top Parser that transform the map into a list of dict."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    __map: Path = PrivateAttr(default_factory=Path)
    __parsed_map: dict[str, dict[str, Any]] = PrivateAttr(default_factory=dict)

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        self.__map = MapSelector().select_map()
        self.__parse_file()

    def __trim_comments(self, line: str) -> str:
        """Trim a line until a comment character '#'."""
        end = len(line)
        if '#' in line:
            end = line.index('#')
        return line[:end].strip().strip('\n')

    def __get_metadata(self, metadata: str) -> dict[str, Any]:
        """Convert bracketed key-value metadata text into a dictionary."""
        metadata = "{" + metadata.replace(" ", ", ") + "}"
        metadata = re.sub(
            r"(\w+)=(\w+)",
            r'"\1": "\2"',
            metadata
        )
        metadata_dict = loads(metadata)
        return metadata_dict

    def __get_drone_numbers(self, line: str) -> dict[str, str]:
        """Parse and validate the drone count declaration."""
        drone_numbers: dict[str, Any] = {}
        pattern = re.compile(
            r"^nb_drones:\s?(?P<nb_drones>(\+?)\d+)$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            raise ValueError(
                "Invalid Syntax found\n"
                f"[ERROR line] {line}")
        drone_numbers = match_line.groupdict()
        drone_numbers["nb_drones"] = int(drone_numbers["nb_drones"])
        return drone_numbers

    def __get_hub(self, line: str) -> dict[str, Any]:
        """Parse a hub declaration into a dictionary."""
        hub: dict[str, Any] = {}
        pattern = re.compile(
            r"^(?P<type>hub|start_hub|end_hub):\s{1}"
            r"(?P<name>[^\s-]+)\s{1,}"
            r"(?P<x>[+-]?\d+)\s{1,}"
            r"(?P<y>[+-]?\d+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            raise ValueError(
                "Invalid Syntax found\n"
                f"[ERROR line] {line}")
        hub = match_line.groupdict()
        metadata = hub["metadata"]
        hub["metadata"] = {}
        if metadata:
            try:
                hub["metadata"] = self.__get_metadata(metadata)
            except Exception:
                raise ValueError(
                    "Invalid Syntax found.\n"
                    f"[ERROR line] {line}"
                )
        return hub

    def __get_connection(self, line: str) -> dict[str, Any]:
        """Parse a hub connection declaration into a dictionary."""
        connection: dict[str, Any] = {}
        pattern = re.compile(
            r"^connection:\s{0,}"
            r"(?P<hub_a>[^\s-]+)-"
            r"(?P<hub_b>[^\s-]+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.match(line)
        if not match_line:
            raise ValueError(
                "Invalid Syntax found\n"
                f"[ERROR line] {line}")
        connection = match_line.groupdict()
        metadata = connection["metadata"]
        connection["metadata"] = {}
        if metadata:
            connection["metadata"] = self.__get_metadata(metadata)
        return connection

    def __parse_file(self) -> None:
        """Read the map file and store its important value."""
        path = Path(self.__map)
        names: list[str] = []
        nb_drones: list[dict[str, Any]] = []
        types: list[str] = []
        coordinates: list[tuple[int, ...]] = []
        with path.open(mode="r") as opened_file:
            for line in opened_file:
                line = self.__trim_comments(line)
                if not line.strip():
                    continue
                if "nb_drones:" in line:
                    drones_number = self.__get_drone_numbers(line)
                    self.__parsed_map[line] = drones_number
                    nb_drones.append(drones_number)
                    if len(nb_drones) > 1:
                        raise ValueError(
                            "Duplicate definition of 'nb_drones' found."
                            f"\n[ERROR line] {line}"
                        )
                elif any(
                    hub_type in line
                    for hub_type in ("start_hub:", "end_hub:", "hub:")
                ):
                    hub = self.__get_hub(line)
                    self.__parsed_map[line] = hub
                    name = hub["name"]
                    h_type = hub["type"]
                    h_coordinate = (int(hub["x"]), int(hub["y"]))
                    if name in names:
                        raise ValueError(
                            f"The hub named '{name}' "
                            "has already been defined."
                            f"\n[ERROR line] {line}"
                        )
                    if h_type in types:
                        raise ValueError(
                            f"'{h_type}' has already been defined.\n"
                            f"There can only be one'{h_type}'."
                            f"\nERROR line] {line}"
                        )
                    if h_coordinate in coordinates:
                        raise ValueError(
                            f"the coordinate '{h_coordinate}' is already used"
                            "by another Hub."
                            f"\n[ERROR line] {line}"
                        )
                    coordinates.append(h_coordinate)
                    names.append(name)
                    if h_type in ("start_hub", "end_hub"):
                        types.append(h_type)
                elif "connection:" in line:
                    connection = self.__get_connection(line)
                    self.__parsed_map[line] = connection
                else:
                    raise ValueError(
                        f"The line '{line}' has an invalid syntax."
                    )
            if len(types) != 2:
                raise ValueError(
                    "There must be one start_hub and one end_hub."
                )

    def parse_map_dict(self) -> dict[str, dict[str, Any]]:
        """Return the list of dictionary representation of the mapped file."""
        return self.__parsed_map


class MainParser(BaseModel):
    """A Top Parser that a Json_File representation of the map."""

    __map_dict: dict[str, dict[str, Any]] = PrivateAttr(
        default_factory=dict
    )
    __nb_drones: int = PrivateAttr()
    __hubs: dict[str, Hub] = PrivateAttr(default_factory=dict)
    __drones: list[Drone] = PrivateAttr(default_factory=list)

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        self.__map_dict = MapDict().parse_map_dict()
        self.__store_dicts()
        if not 0 < self.__nb_drones <= 1000:
            line = list(self.__map_dict.keys())[0]
            raise ValueError(
                "The nbr_drones should be 0 < nbr_drones <= 1000.\n"
                f"[ERROR line] {line}"
            )
        self.__init_drones()

    def __store_dicts(self) -> None:
        """Store parsed drone, hub, and connection dictionaries."""
        dicts = list(self.__map_dict.values())
        if dicts and dicts[0].get("nb_drones") is None:
            line = list(self.__map_dict.keys())[0]
            raise ValueError(
                "The first line should start with the"
                " definition of numbers of drones.\n"
                f"[ERROR line] {line}"
            )
        for line, map_dct in self.__map_dict.items():
            dct = map_dct
            try:
                if dct.get("nb_drones") is not None:
                    self.__nb_drones = dct["nb_drones"]
                elif dct.get("name"):
                    self.__store_hubs(dct)
                elif dct.get("hub_a"):
                    self.__connect_hubs(dct)
            except ValidationError:
                raise ValueError(
                    f"The line '{line}' has an invalid syntax."
                )
            except ValueError as e:
                raise ValueError(
                    f"{e}\n"
                    f"[ERROR line] {line}"
                )

    def __store_hubs(self, hub: dict[str, Any]) -> None:
        """Validate and store a parsed hub in the hub collection."""
        from enums import ZoneType
        if hub["metadata"].get("zone"):
            hub["metadata"]["zone"] = (
                ZoneType(hub["metadata"]["zone"])
            )
        hub["metadata"] = HubMetadata.model_validate(
            hub["metadata"]
        )
        hub["type"] = HubType(hub["type"])
        self.__hubs.update(
            {hub["name"]: Hub.model_validate(hub)}
        )

    def __connect_hubs(self, connection: dict[str, Any]) -> None:
        """Create a bidirectional hub connection from parsed data."""
        from classes import ConnectionMetadata
        hubs = self.__hubs
        hub_a, hub_b, metadata = connection.values()
        stored_hub_a: Hub | None = hubs.get(hub_a)
        stored_hub_b: Hub | None = hubs.get(hub_b)
        if not (stored_hub_b and stored_hub_a):
            raise ValueError("A Hub Connection Error has happened.")
        link_metadata = ConnectionMetadata.model_validate(metadata)
        link_capacity = link_metadata.max_link_capacity
        if stored_hub_a and stored_hub_a and (
            stored_hub_b.name in stored_hub_a.neighbor or
            stored_hub_a.name in stored_hub_b.neighbor
        ):
            raise ValueError(
                f"The Hub Connection '{hub_a} - {hub_b}' already exists."
            )
        stored_hub_a.neighbor[stored_hub_b.name] = link_capacity
        stored_hub_b.neighbor[stored_hub_a.name] = link_capacity

    def __init_drones(self) -> None:
        """Initialize the configured number of drones."""
        for i in range(self.__nb_drones):
            drone = Drone(id=i + 1)
            self.__drones.append(drone)

    def parse(self) -> tuple[list[Drone], dict[str, Hub]]:
        """Return the list of initialized drones and Hubs."""
        return (self.__drones, self.__hubs)
