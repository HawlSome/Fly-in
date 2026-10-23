#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/10/23 07:17:20 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from sys import argv
from pathlib import Path
from typing import Any
from classes import Hub, HubMetadata, Drone
from enums import HubType
import re


class MapDict:
    """A Top Parser that transform the map into a dict."""

    def __init__(self) -> None:
        """Initialize the FileParser Class."""
        _, maps = argv
        self.__map = maps
        self.__map_dict: dict[str, Any] = {}
        self.__hubs: list[dict[str, Any]] = []
        self.__connection: list[dict[str, Any]] = []
        self.__parse_file()
        self.__map_dict["hubs"] = self.__hubs
        self.__map_dict["connection"] = self.__connection

    @property
    def __drone_number_pattern(self) -> re.Pattern:
        return re.compile(
            r"^nb_drones:\s?(?P<nb_drones>(\+?)\d+)$"
        )

    @property
    def __hubs_pattern(self) -> re.Pattern:
        return re.compile(
            r"^(?P<hub_type>hub|start_hub):\s{0,1}"
            r"(?P<name>[^\s-])\s{1,}"
            r"(?P<x>[+-]{0,1}\d+)\s{1,}"
            r"(?P<y>[+-]{0,1}\d+)\s{1,}"
            r"""\[{1,1}(((?P<meta_key>max_drones|zone|color)=
            (?P<meta_value>[^\s]+)\s{0,})){0,}\]$
            """
        )

    def __trim_comments(self, line: str) -> str:
        """Trim a line until a comment character '#'."""
        end = len(line) - 1
        if '#' in line:
            end = line.index('#')
        return line[:end].strip()

    def __get_drone_numbers(self, line: str) -> dict[str, str]:
        drone_numbers: dict[str, str] = {"nb_drones": ""}
        key_values = [value.strip() for value in line.split(':')]
        if len(key_values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = key_values.index('nb_drones')
        drone_numbers["nb_drones"] = key_values[key + 1]
        if not drone_numbers["nb_drones"]:
            raise ValueError(f"The line '{line}' contains invalid value.")
        return drone_numbers

    def __get_hub(
        self, line: str, hub_type: str = "hub"
    ) -> dict[str, Any]:
        hub: dict[str, Any] = {
                "name": hub_type, "x": "", "y": "",
                "metadata": {},
                "type": hub_type
        }
        values = [value for value in line.split(':')]
        if len(values) > 3:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = values.index(hub_type)
        metadata_idx = len(values[key + 1])
        try:
            metadata_idx = values[key + 1].index('[')
        except Exception:
            pass
        metadata = values[key + 1][metadata_idx:]
        str_values = values[key + 1][:metadata_idx - 1].rstrip()
        if str_values.startswith(" "):
            str_values = str_values[1:]
        values = str_values.split(" ")
        if len(values) > 3:
            raise ValueError(f"The line '{line}' contains invalid value.")
        name, x, y = (values[i] for i in range(3))
        if "-" in name:
            raise ValueError(f"The line '{line}' contains invalid value.")
        hub["name"] = name
        hub["x"] = x
        hub["y"] = y
        if metadata and not (
            metadata.startswith('[') and metadata.endswith(']')
        ):
            raise ValueError(f"The line '{line}' contains invalid value.")
        metadata = metadata[1:-1]
        if '[' in metadata or ']' in metadata:
            raise ValueError(f"The line '{line}' contains invalid value.")
        metadata_values: dict[str, Any] = {}
        if metadata:
            try:
                metadata_values = {
                    k: v for value in metadata.split(' ')
                    for k, v in [value.split('=')]
                }
            except Exception:
                raise ValueError(f"The line '{line}' contains invalid value.")
        hub["metadata"] = metadata_values
        return hub

    def __get_connection(self, line: str) -> dict[str, Any]:
        connection: dict[str, Any] = {
                "hub_a": "", "hub_b": "",
                "metadata": {}
        }
        values = [value.strip() for value in line.split(':')]
        if len(values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = values.index("connection")
        metadata_idx = len(values[key + 1])
        try:
            metadata_idx = values[key + 1].index('[')
        except Exception:
            pass
        metadata = values[key + 1][metadata_idx:]
        values = values[key + 1][:metadata_idx].strip().split("-")
        if len(values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        hub_a, hub_b = (values[i] for i in range(2))
        connection["hub_a"] = hub_a
        connection["hub_b"] = hub_b
        if metadata and not (
            metadata.startswith('[') and metadata.endswith(']')
        ):
            raise ValueError(f"The line '{line}' contains invalid value.")
        metadata = metadata[1:-1]
        if '[' in metadata or ']' in metadata:
            raise ValueError(f"The line '{line}' contains invalid value.")
        metadata_values: dict[str, Any] = {}
        if metadata:
            try:
                metadata_values = {
                    k: v for value in metadata.split(' ')
                    for k, v in [value.split('=')]
                }
            except Exception:
                raise ValueError(f"The line '{line}' contains invalid value.")
        connection["metadata"] = metadata_values
        return connection

    def __parse_file(self) -> None:
        """Read the map file and store its important value."""
        path = Path(self.__map)
        with path.open(mode="r") as opened_file:
            for line in opened_file:
                line = self.__trim_comments(line).lower()
                if not line.strip():
                    continue
                if "nb_drones" in line:
                    self.__map_dict = (
                        self.__get_drone_numbers(line)
                    )
                elif "start_hub" in line:
                    self.__hubs.append(
                        self.__get_hub(line, "start_hub")
                    )
                elif "end_hub" in line:
                    self.__hubs.append(
                        self.__get_hub(line, "end_hub")
                    )
                elif "hub" in line:
                    self.__hubs.append(
                        self.__get_hub(line, "hub")
                    )
                elif "connection" in line:
                    self.__connection.append(
                        self.__get_connection(line)
                    )
                else:
                    raise ValueError(
                        f"The line '{line}' contains invalid value."
                    )

    def parse_map_dict(self) -> dict[str, Any]:
        """Return the dictionary representation of the mapped file."""
        return self.__map_dict


class MainParser:
    """A Top Parser that a Json_File representation of the map."""

    def __init__(self) -> None:
        """Initialize the instance of the actual class."""
        self.__map_dict = MapDict().parse_map_dict()
        self.__nb_drones = int(self.__map_dict["nb_drones"])
        self.__hubs: list[Hub] = []
        self.__drones: list[Drone] = []
        self.__store_hubs()
        self.__connect_hubs()
        self.__init_drones()

    def __store_hubs(self) -> None:
        from enums import HubType, ZoneType
        hubs = self.__map_dict["hubs"]
        for hub in hubs:
            if hub["metadata"].get("zone"):
                hub["metadata"]["zone"] = (
                    ZoneType(hub["metadata"]["zone"])
                )
            hub["metadata"] = HubMetadata.model_validate(
                hub["metadata"]
            )
            hub["type"] = HubType(hub["type"])
            self.__hubs.append(
                Hub.model_validate(hub)
            )

    def __connect_hubs(self) -> None:
        from classes import ConnectionMetadata
        hubs = {hub.name: hub for hub in self.__hubs}
        connections = self.__map_dict["connection"]
        for connection in connections:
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
        hubs = self.__hubs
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

    def parse(self) -> tuple[list[Drone], list[Hub]]:
        """Return the list of initialized drones and Hubs."""
        return (self.__drones, self.__hubs)
