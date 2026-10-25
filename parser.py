#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/10/25 12:32:24 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from sys import argv
from pathlib import Path
from typing import Any
from classes import Hub, HubMetadata, Drone
from enums import HubType
import re
from json import loads


class MapDict:
    """A Top Parser that transform the map into a list of dict."""

    def __init__(self) -> None:
        """Initialize the FileParser Class."""
        _, maps = argv
        self.__map = maps
        self.__parsed_map: list[dict[str, Any]] = []
        self.__parse_file()

    def __trim_comments(self, line: str) -> str:
        """Trim a line until a comment character '#'."""
        end = len(line)
        if '#' in line:
            end = line.index('#')
        return line[:end].strip().strip('\n')

    def __get_metadata(self, metadata: str) -> dict[str, Any]:
        metadata = "{" + metadata.replace(" ", ", ") + "}"
        metadata = re.sub(
            r"(\w+)=(\w+)",
            r'"\1": "\2"',
            metadata
        )
        metadata_dict = loads(metadata)
        return metadata_dict

    def __get_drone_numbers(self, line: str) -> dict[str, str]:
        drone_numbers: dict[str, Any] = {}
        pattern = re.compile(
            r"^nb_drones:\s?(?P<nb_drones>(\+?)\d+)$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            raise ValueError(f"The line --{line}-- is an invalid format.")
        drone_numbers = match_line.groupdict()
        drone_numbers["nb_drones"] = int(drone_numbers["nb_drones"])
        return drone_numbers

    def __get_hub(self, line: str) -> dict[str, Any]:
        hub: dict[str, Any] = {}
        pattern = re.compile(
            r"^(?P<type>hub|start_hub|end_hub):\s{0,}"
            r"(?P<name>[^\s-]+)\s{1,}"
            r"(?P<x>[+-]?\d+)\s{1,}"
            r"(?P<y>[+-]?\d+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            raise ValueError(f"The line --{line}-- is an invalid format.")
        hub = match_line.groupdict()
        metadata = hub["metadata"]
        hub["metadata"] = {}
        if metadata:
            hub["metadata"] = self.__get_metadata(metadata)
        return hub

    def __get_connection(self, line: str) -> dict[str, Any]:
        connection: dict[str, Any] = {}
        pattern = re.compile(
            r"^connection:\s{0,}"
            r"(?P<hub_a>[^\s-]+)-"
            r"(?P<hub_b>[^\s-]+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.match(line)
        if not match_line:
            raise ValueError(f"The line --{line}-- is an invalid format.")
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
        with path.open(mode="r") as opened_file:
            for line in opened_file:
                line = self.__trim_comments(line).lower()
                if not line.strip():
                    continue
                if "nb_drones" in line:
                    drones_number = self.__get_drone_numbers(line)
                    self.__parsed_map.append(drones_number)
                    nb_drones.append(drones_number)
                    if len(nb_drones) > 1:
                        raise ValueError(
                            f"\n[line] {line}\n"
                            "Duplicate definition of 'nb_drones' found."
                        )
                elif any(
                    hub_type in line
                    for hub_type in ("start_hub", "end_hub", "hub")
                ):
                    hub = self.__get_hub(line)
                    self.__parsed_map.append(hub)
                    name = hub["name"]
                    h_type = hub["type"]
                    if name in names:
                        raise ValueError(
                            f"\n[line] {line}\n"
                            f"The hub named '{name}' "
                            "has already been defined."
                        )
                    if h_type in types:
                        raise ValueError(
                            f"\n[line] {line}\n"
                            f"'{h_type}' has already been defined.\n"
                            f"There can only be one'{h_type}'."
                        )
                    names.append(name)
                    if h_type in ("start_hub", "end_hub"):
                        types.append(h_type)
                elif "connection" in line:
                    connection = self.__get_connection(line)
                    self.__parsed_map.append(connection)
                else:
                    raise ValueError(
                        f"The line '{line}' contains invalid value."
                    )
            if len(types) != 2:
                raise ValueError(
                    "There must be one start_hub and one end_hub."
                )

    def parse_map_dict(self) -> list[dict[str, Any]]:
        """Return the list of dictionary representation of the mapped file."""
        return self.__parsed_map


class MainParser:
    """A Top Parser that a Json_File representation of the map."""

    def __init__(self) -> None:
        """Initialize the instance of the actual class."""
        self.__map_dict = MapDict().parse_map_dict()
        self.__nb_drones: int
        self.__hubs: dict[str, Hub] = {}
        self.__drones: list[Drone] = []
        self.__store_dicts()
        self.__init_drones()

    def __store_dicts(self) -> None:
        dicts = self.__map_dict
        if dicts and not dicts[0].get("nb_drones"):
            raise ValueError(
                "The first line should start with the"
                " definition of numbers of drones."
            )
        while self.__map_dict:
            dct = self.__map_dict.pop(0)
            if dct.get("nb_drones"):
                self.__nb_drones = dct["nb_drones"]
            elif dct.get("name"):
                self.__store_hubs(dct)
            elif dct.get("hub_a"):
                self.__connect_hubs(dct)

    def __store_hubs(self, hub: dict[str, Any]) -> None:
        from enums import HubType, ZoneType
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
        from classes import ConnectionMetadata
        hubs = self.__hubs
        hub_a, hub_b, metadata = connection.values()
        stored_hub_a: Hub | None = hubs.get(hub_a)
        stored_hub_b: Hub | None = hubs.get(hub_b)
        if not (stored_hub_b and stored_hub_a):
            raise ValueError("A Hub Connection Error has happened.")
        link_metadata = ConnectionMetadata.model_validate(metadata)
        link_capacity = link_metadata.max_link_capacity
        link_a_b = (stored_hub_b, link_capacity)
        link_b_a = (stored_hub_a, link_capacity)
        if (
            (
                link_a_b in stored_hub_a.next_hub
                or link_a_b in stored_hub_b.prev_hub
            ) or
            (
                link_b_a in stored_hub_b.next_hub
                or link_b_a in stored_hub_a.prev_hub
            )
        ):
            raise ValueError(
                f"The Hub Connection '{hub_a} - {hub_b}' already exists."
            )
        stored_hub_a.next_hub.append(link_a_b)
        stored_hub_b.prev_hub.append(link_b_a)

    def __get_start_hub(self) -> Hub:
        hubs = self.__hubs.values()
        start_hub: Hub
        for hub in hubs:
            if hub.type == HubType.START:
                start_hub = hub
        return start_hub

    def __init_drones(self) -> None:
        start_hub = self.__get_start_hub()
        for i in range(self.__nb_drones):
            drone = Drone(id=i + 1)
            drone.move_to_hub(origin=None, dest=start_hub)
            self.__drones.append(drone)

    def parse(self) -> tuple[list[Drone], dict[str, Hub]]:
        """Return the list of initialized drones and Hubs."""
        return (self.__drones, self.__hubs)
