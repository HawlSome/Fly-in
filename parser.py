#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/10/17 00:10:47 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from sys import argv
from pathlib import Path
from typing import Any


class FileParser:
    """A Top Parser that transform the map into a Json_File."""

    def __init__(self) -> list[dict[str, Any]]:
        """Initialize the FileParser Class."""
        _, maps = argv
        self.maps = maps
        self.maps_representation: list[dict[str, Any]] = []
        return self.maps_representation

    def __trim_comments(self, line: str) -> str:
        """Trim a line until a comment character '#'."""
        end = len(line) - 1
        if '#' in line:
            end = line.index('#')
        return line[:end]

    def __get_drone_numbers(self, line: str) -> dict[str, str]:
        drone_numbers: dict[str, str] = {"nb_drones": ""}
        key_values = [value.strip() for value in line.split(':')]
        if len(key_values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = key_values.index('nb_drones')
        drone_numbers["nb_drones"] = key_values[key + 1]
        return drone_numbers

    def __get_start_hub(
        self, line: str, hub_type: str = "hub"
    ) -> dict[str, Any]:
        start_hub: dict[str, Any] = {
            hub_type: {
                "name": hub_type, "x": "", "y": "",
                "metadata": {}
            }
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
        if len(values) < 3 or len(values) > 4:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = 0
        x, y = (values[key + 1], values[key + 2])
        start_hub[hub_type]["name"] = values[0]
        start_hub[hub_type]["x"] = x
        start_hub[hub_type]["y"] = y
        if metadata and not (
            metadata.startswith('[') and metadata.endswith(']')
        ):
            raise ValueError(f"The line '{line}' contains invalid value.")
        metadata = metadata[1:-1]
        metadata_values: dict[str, Any] = {}
        if metadata:
            try:
                metadata_values = {
                    k: v for value in metadata.split(' ')
                    for k, v in [value.split('=')]
                }
            except Exception:
                raise ValueError(f"The line '{line}' contains invalid value.")
        start_hub["meta_data"] = metadata_values
        return start_hub

    def parse_file(self) -> None:
        """Read the map file and store its important value."""
        path = Path(self.maps)
        with path.open(mode="r") as opened_file:
            for line in opened_file:
                line = self.__trim_comments(line)
                if not line.strip():
                    continue
                if "nb_drones" in line:
                    self.maps_representation.append(
                        self.__get_drone_numbers(line)
                    )
                elif "start_uhb" in line:
                    self.maps_representation.append(
                        self.__get_start_hub(line, "start_hub")
                    )


class MainParser:
    """A Top Parser that a Json_File representation of the map."""

    pass
