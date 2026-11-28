#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   parser.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 17:26:47 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 14:51:03 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing all the Parser Classes for the project."""
import re
import sys
from typing import Any
from pydantic import ValidationError
from classes import (
    Hub, Drone, HubType, ZoneType, HubMetadata, ConnectionMetadata
)
from pathlib import Path
from map_selector import MapSelector
from helper import Helper
from errors import LineError, EmptyFileError, MissingLineError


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
        with file.open(mode="r", encoding="utf-8") as opened_file:
            for number, raw_line in enumerate(opened_file, start=1):
                line = Helper.trim_comments(raw_line)
                if not line:
                    continue
                self.__lines[number] = line

    def __report_validation_error(
        self, ve: ValidationError, *, line: str, num_line: int
    ) -> None:
        """Print every validation error of a line, then exit."""
        for e in ve.errors():
            value = e.get("input")
            input_part = f"  Input: {value}\n" if value else ""
            print(
                f"[ERROR] {LineError.__name__}\n"
                f"{input_part if 'blocked' not in e['msg'] else ''}"
                f"  Error message: {e['msg']}\n"
                f"[ERROR SOURCE] line{num_line} - {line}\n",
                file=sys.stderr
            )
        sys.exit(1)

    def __parse_drone(self, *, line: str, num_line: int) -> None:
        """Parse the drone line."""
        pattern = {
            "nb_drones_key": r"^(?P<key>nb_drones):\s{1,}",
            "nb_drones_values": r"(?P<value>\+?\d+)"
        }
        if num_line != min(self.__lines.keys()):
            num_line = min(self.__lines.keys())
            line = self.__lines[num_line]
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                "The first line of the map file should be the nb_drones"
                " definition.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        remaining = line
        result: dict[str, Any] = {
            "key": "",
            "value": ""
        }
        for k, v in pattern.items():
            match = re.match(v, remaining)
            if not match:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    f"Invalid '{k}': {remaining}\n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
            result.update(match.groupdict())
            remaining = remaining[match.end():]
        if remaining:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Extra content found: {remaining}\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        try:
            nb_drones = int(result["value"])
            if not 0 < nb_drones <= 1000:
                raise ValueError
        except ValueError:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"value out of bound (1 - 1000): {result['value']}.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            ) from None
        for i in range(1, nb_drones + 1):
            self.__drones.append(Drone(id=i))

    def __parse_hub_metadata(
        self, *, metadata_str: str, line: str, num_line: int
    ) -> HubMetadata | None:
        """Parse the hub_metada."""
        metadata: HubMetadata | None = None
        result: dict[str, Any] = {
            "zone": "normal",
            "max_drones": "1",
            "color": "black"
        }
        remaining = metadata_str
        pattern = re.compile(
            r"\s{0,}(?P<key>zone|max_drones|color)=(?P<value>\w+)\s{0,}"
        )
        while remaining:
            match = pattern.match(remaining)
            if not match:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    f"Invalid syntax: {remaining!r} \n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
            result[match.group("key")] = match.group("value")
            remaining = remaining[match.end():]
        try:
            result["zone"] = ZoneType(result["zone"])
        except ValueError:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Invalid zone: {result['zone']} \n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            ) from None
        try:
            metadata = HubMetadata.model_validate(result)
        except ValidationError as ve:
            self.__report_validation_error(ve, line=line, num_line=num_line)
        return metadata

    def __parse_hubs(
        self, *, line: str, num_line: int, names: list[str],
        types: list[str], coordinates: list[tuple[int, int]]
    ) -> None:
        """Parse the hub lines."""
        pattern = {
            "hub_type": r"^(?P<type>hub|start_hub|end_hub):\s{1,}",
            "hub_name": r"(?P<name>[^\s-]+)\s{1,}",
            "hub_x": r"(?P<x>[+-]?\d+)\s{1,}",
            "hub_y": r"(?P<y>[+-]?\d+)",
            "hub_metadata": r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        }
        result: dict[str, Any] = {
            key: "" for key in ("type", "name", "x", "y", "metadata")
        }
        remaining = line
        for k, v in pattern.items():
            match = re.match(v, remaining)
            if not match:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    f"Invalid '{k}': {remaining!r} \n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
            result.update(match.groupdict())
            remaining = remaining[match.end():]
        if remaining:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Extra content found: {remaining}\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        if result["name"] in names:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"duplicate name found: {result['name']}.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        x, y = int(result["x"]), int(result["y"])
        if (x, y) in coordinates:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"duplicate coordinate found: {(x, y)}.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        if (
            result["type"] in ["start_hub", "end_hub"] and
            result["type"] in types
        ):
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"duplicate hub_type found: {result['type']}.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        names.append(result["name"])
        coordinates.append((x, y))
        if result["type"] in ["start_hub", "end_hub"]:
            types.append(result["type"])
        result["type"] = HubType(result["type"])
        metadata = self.__parse_hub_metadata(
            metadata_str=result["metadata"] or "",
            line=line, num_line=num_line
        )
        if not metadata:
            metadata = HubMetadata()
        result["metadata"] = metadata
        try:
            self.__hubs[result["name"]] = Hub.model_validate(result)
        except ValidationError as ve:
            self.__report_validation_error(ve, line=line, num_line=num_line)

    def __parse_connection_metadata(
        self, *, metadata_str: str, line: str, num_line: int
    ) -> ConnectionMetadata | None:
        """Parse the connection metadata."""
        metadata: ConnectionMetadata | None = None
        result: dict[str, Any] = {"max_link_capacity": "1"}
        remaining = metadata_str
        pattern = re.compile(
            r"\s{0,}(?P<key>max_link_capacity)=(?P<value>[\+\-]?\d+)\s{0,}"
        )
        while remaining:
            match = pattern.match(remaining)
            if not match:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    f"Invalid syntax: {remaining!r} \n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
            result[match.group("key")] = match.group("value")
            remaining = remaining[match.end():]
        try:
            metadata = ConnectionMetadata.model_validate(result)
        except ValidationError as ve:
            self.__report_validation_error(ve, line=line, num_line=num_line)
        return metadata

    def __parse_connections(self, *, line: str, num_line: int) -> None:
        """Parse the connection lines."""
        pattern = {
            "connection_key": r"^connection:\s{0,}",
            "hub_a": r"(?P<hub_a>[^\s-]+)-",
            "hub_b": r"(?P<hub_b>[^\s-]+)",
            "connection_metadata": r"(\s{1,}\[(?P<metadata>[^\]]{0,})\]){0,1}$"
        }
        result: dict[str, Any] = {
            key: "" for key in ("hub_a", "hub_b", "metadata")
        }
        remaining = line
        for k, v in pattern.items():
            match = re.match(v, remaining)
            if not match:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    f"Invalid '{k}': {remaining!r} \n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
            result.update(match.groupdict())
            remaining = remaining[match.end():]
        if remaining:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Extra content found: {remaining}\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        metadata = self.__parse_connection_metadata(
            metadata_str=result["metadata"] or "",
            line=line, num_line=num_line
        )
        if not metadata:
            metadata = ConnectionMetadata()
        hub_a = self.__hubs.get(result["hub_a"])
        hub_b = self.__hubs.get(result["hub_b"])
        if not hub_a:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Unknown hub: {result['hub_a']} \n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        if not hub_b:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"Unknown hub: {result['hub_b']} \n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        if hub_a.name == hub_b.name:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                f"A hub cannot be connected to itself: {hub_a.name}.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        if hub_a.name in hub_b.neighbor or hub_b.name in hub_a.neighbor:
            raise LineError(
                f"[ERROR] {LineError.__name__} - "
                "Duplicate connection.\n"
                f"[ERROR SOURCE] line{num_line} - {line}"
            )
        capacity = metadata.max_link_capacity
        hub_a.neighbor[hub_b.name] = capacity
        hub_b.neighbor[hub_a.name] = capacity

    def __parse_lines(self) -> None:
        """Parse through all lines."""
        names: list[str] = []
        types: list[str] = []
        coordinates: list[tuple[int, int]] = []
        if not self.__lines:
            raise EmptyFileError(
                f"[ERROR] {EmptyFileError().__class__.__name__} - "
                "No content has been found."
            )
        for num_line, line in self.__lines.items():
            if line.startswith("nb_drones"):
                self.__parse_drone(line=line, num_line=num_line)
            elif line.startswith(("hub:", "start_hub:", "end_hub:")):
                self.__parse_hubs(
                    line=line, num_line=num_line, names=names,
                    types=types, coordinates=coordinates
                )
            elif line.startswith("connection:"):
                self.__parse_connections(line=line, num_line=num_line)
            else:
                raise LineError(
                    f"[ERROR] {LineError.__name__} - "
                    "Unkown syntax.\n"
                    f"[ERROR SOURCE] line{num_line} - {line}"
                )
        if not self.__drones:
            raise MissingLineError(
                f"[ERROR] {MissingLineError.__name__} - "
                "Missing 'nb_drones' definition."
            )
        if not len(types):
            raise MissingLineError(
                f"[ERROR] {MissingLineError.__name__} - "
                "Missing 'start_hub' and 'end_hub' definitions."
            )
        if "start_hub" not in types:
            raise MissingLineError(
                f"[ERROR] {MissingLineError.__name__} - "
                "Missing 'start_hub' definition."
            )
        if "end_hub" not in types:
            raise MissingLineError(
                f"[ERROR] {MissingLineError.__name__} - "
                "Missing 'end_hub' definition."
            )

    def parse(self) -> tuple[list[Drone], dict[str, Hub]]:
        """Return the list of initialized drones and Hubs."""
        return (self.__drones, self.__hubs)
