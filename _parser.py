# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   _parser.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/27 01:40:33 by varandri            #+#    #+#            #
#   Updated: 2026/11/27 08:04:52 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains all necesssary code for the parsing."""

import re
from typing import Any
from classes import Hub, Drone, HubType, ZoneType
from pathlib import Path
from map_selector import MapSelector
from helper import Helper
from errors import LineError


class Parser:
    """A parser Class that help with parsing."""

    def __init__(self) -> None:
        """Initialize an instance of this class."""
        self.__hubs: dict[str, Hub] = {}
        self.__lines: dict[int, str] = {}
        self.__drones: list[Drone] = []
        self.__map: Path = MapSelector().select_map()
        self.__parse_file()
        self.__parse_lines()

    def __parse_file(self) -> None:
        """Parse the map into a dict of line number and line."""
        file = Path(self.__map)
        with file.open(mode="r") as opened_file:
            for number, line in enumerate(opened_file):
                line = Helper.trim_comments(line)
                if not line:
                    continue

    def __parse_drone_lines(self, line: str, num_line: int) -> None:
        pattern = re.compile(
            r"^nb_drones:\s?(?P<nb_drones>(\+?)\d+)$"
        )
        match_line = pattern.fullmatch(line)
        if num_line != min(self.__lines.keys()):
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                "The fist line should always be the first non"
                " commented line.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})"
            )
        if not match_line:
            self.__check_drone_lines(line, num_line)
            return
        drones = int(match_line.groupdict()["nb_drones"])
        if not 0 < drones <= 1000:
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                "The nb_drones values should be a non null integer"
                " and be <= 1000.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})"
            )
        for i in range(1, (drones + 1)):
            pass

    def __check_drone_lines(self, line: str, num_line: int) -> None:
        split_line = line.replace(":", "").split(" ")
        if len(split_line) != 2:
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                "Invalid syntax found.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})\n"
                "[EXPECTED] nb_drones: value(int)"
            )
        if split_line[0] != "nb_drones":
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                "No 'nb_drones:' key found.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})\n"
            )
        try:
            int(split_line[1].strip())
        except Exception:
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                f"'{split_line[1].strip()}' is not a valid Integer.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})\n"
            )

    def __parse_hub_lines(self, line: str, num_line: int) -> None:
        pattern = re.compile(
            r"^(?P<type>hub|start_hub|end_hub):\s{1}"
            r"(?P<name>[^\s-]+)\s{1,}"
            r"(?P<x>[+-]?\d+)\s{1,}"
            r"(?P<y>[+-]?\d+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            self.__check_hub_lines(line, num_line)
            return
        hub_line = match_line.groupdict()
        if hub_line.get("metadata", None):
            # metadata: dict[str, Any] = hub_line["metadata"]
            # hub_line["metadata"]["zone"] = ZoneType()
            pass

    def __check_hub_lines(self, line: str, num_line: int) -> None:
        pattern = re.compile(
            r"^(?P<type>hub|start_hub|end_hub):\s{1}"
            r"(?P<name>.+)\s{1,}"
            r"(?P<x>.+)\s{1,}"
            r"(?P<y>.+)"
            r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        )
        match_line = pattern.fullmatch(line)
        if not match_line:
            raise LineError(
                f"[ERROR] {LineError.__class__.__name__}: "
                f"'{line.split()[0]}' is not a valid key.\n"
                f"[ERROR SOURCE] {line}. (at line: {num_line})\n"
            )
        check_line_hub = match_line.groupdict()
        name = check_line_hub["name"]
        

    def __check_hub_metadata(self, h_metadata: str) -> None:
        pass

    def __parse_link_lines(self, line: str) -> None:
        pass

    def __check_link_lines(self, line: str) -> None:
        pass

    def __check_link_metadata(self, h_metadata: str) -> None:
        pass

    def __parse_lines(self) -> None:
        for num_line, line in self.__lines.items():
            if "nb_drones" in line:
                self.__parse_drone_lines(line, num_line)
