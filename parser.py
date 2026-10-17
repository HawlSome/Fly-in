#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/10/18 00:03:40 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from sys import argv
from pathlib import Path
from typing import Any
from json import dump


class MapJson:
    """A Top Parser that transform the map into a Json_File."""

    def __init__(self) -> None:
        """Initialize the FileParser Class."""
        _, maps = argv
        json_file = Path("map.json")
        self.map = maps
        self.json: list[dict[str, Any]] = []
        self.hubs: list[dict[str, Any]] = []
        self.connection: list[dict[str, Any]] = []
        with json_file.open(mode="w") as file:
            dump(self.json, file, indent=2)
        self.parse_file()
        self.json.append({"hubs": self.hubs})
        self.json.append({"connection": self.connection})
        with json_file.open(mode="w") as file:
            dump(self.json, file, indent=2)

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
        values = [value.strip() for value in line.split(':')]
        if len(values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = values.index(hub_type)
        metadata_idx = len(values[key + 1])
        try:
            metadata_idx = values[key + 1].index('[')
        except Exception:
            pass
        metadata = values[key + 1][metadata_idx:]
        values = values[key + 1][:metadata_idx].strip().split(" ")
        if len(values) != 3:
            raise ValueError(f"The line '{line}' contains invalid value.")
        name, x, y = (values[i] for i in range(3))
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

    def parse_file(self) -> None:
        """Read the map file and store its important value."""
        path = Path(self.map)
        with path.open(mode="r") as opened_file:
            for line in opened_file:
                line = self.__trim_comments(line).lower()
                if not line.strip():
                    continue
                if "nb_drones" in line:
                    self.json.append(
                        self.__get_drone_numbers(line)
                    )
                elif "start_hub" in line:
                    self.hubs.append(
                        self.__get_hub(line, "start_hub")
                    )
                elif "end_hub" in line:
                    self.hubs.append(
                        self.__get_hub(line, "end_hub")
                    )
                elif "hub" in line:
                    self.hubs.append(
                        self.__get_hub(line, "hub")
                    )
                elif "connection" in line:
                    self.connection.append(
                        self.__get_connection(line)
                    )
                else:
                    raise ValueError(
                        f"The line '{line}' contains invalid value."
                    )


class MainParser:
    """A Top Parser that a Json_File representation of the map."""

    pass
