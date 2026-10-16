# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/10/16 07:26:39 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
from sys import argv
from pathlib import Path
from typing import Any


class FileParser:
    """A Top Parser that transform the map into a Json_File."""

    def __init__(self) -> None:
        """Initialize the FileParser Class."""
        _, maps = argv
        self.maps = maps
        self.maps_representation: list[dict[str, Any]] = []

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

    def __get_start_hub(self, line: str) -> dict[str, Any]:
        start_hub: dict[str, Any] = {
            "start_hub": {"x": "", "y": "", "metadata": {}}
        }
        values = [value.strip() for value in line.split(':')]
        if len(values) != 2:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = values.index("start_hub")
        values = values[key + 1].split(" ")
        if len(values) != 4:
            raise ValueError(f"The line '{line}' contains invalid value.")
        key = values.index("start")
        x, y = (values[key + 1], values[key + 2])
        start_hub["start_hub"]["x"] = x
        start_hub["start_hub"]["y"] = y
        metadata = values[key + 3]
        if not (metadata.startswith("[") and metadata.endswith("]")):
            raise ValueError(f"The line '{line}' contains invalid value.")
        values = [
            value.strip() for value in 
            metadata.lstrip("[").rstrip("]").split(" ")
        ]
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
                elif "start_hub" in line:
                    pass


class MainParser:
    """A Top Parser that a Json_File representation of the map."""

    pass
