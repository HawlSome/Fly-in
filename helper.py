#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   helper.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/18 14:01:36 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 01:49:09 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Provide shared coordinate, hub, drone, and color utilities."""

from classes import Hub, Drone
from enums import HubType


class Helper:
    """A helper class that bundles all the helper methods."""

    @staticmethod
    def trim_comments(line: str) -> str:
        """Trim a line until a comment character '#'."""
        end = len(line)
        if '#' in line:
            end = line.index('#')
        return line[:end].strip().strip('\n')

    @staticmethod
    def get_neighbor_link(link: str) -> str:
        """Return the neighbor from a link."""
        if "-" not in link:
            raise ValueError("No link found.")
        return link.split("-")[1]

    @staticmethod
    def __get_min_x(hubs: dict[str, Hub]) -> int:
        """Return the minimal x coordinate among hubs."""
        min_x = 0
        hub = min(hubs, key=lambda name: hubs[name].x)
        min_x = hubs[hub].x
        return min_x

    @staticmethod
    def __get_min_y(hubs: dict[str, Hub]) -> int:
        """Return the minimal y coordinate among hubs."""
        min_y = 0
        hub = min(hubs, key=lambda name: hubs[name].y)
        min_y = hubs[hub].y
        return min_y

    @staticmethod
    def __get_max_x(hubs: dict[str, Hub]) -> int:
        """Return the maximal x coordinate among hubs."""
        max_x = 0
        hub = max(hubs, key=lambda name: hubs[name].x)
        max_x = hubs[hub].x
        return max_x + 1

    @staticmethod
    def __get_max_y(hubs: dict[str, Hub]) -> int:
        """Return the maximal y coordinate among hubs."""
        max_y = 0
        hub = max(hubs, key=lambda name: hubs[name].y)
        max_y = hubs[hub].y
        return max_y + 1

    @staticmethod
    def normalize_y_axis(hubs: dict[str, Hub]) -> None:
        """Make the y axis of the hub to act like normal y axis on visual."""
        for hub in hubs.values():
            hub.y *= -1

    @staticmethod
    def scale_coordinate(*, hubs: dict[str, Hub]) -> None:
        """Scale the coordinate of the hubs."""
        from math import floor
        from screeninfo import get_monitors
        screen_w = get_monitors()[0].width
        screen_h = get_monitors()[0].height
        max_x = Helper.__get_max_x(hubs)
        max_y = Helper.__get_max_y(hubs)
        origin_x = floor(screen_w / 2)
        origin_y = floor(screen_h / 2)
        if max_x != 1:
            max_x += 1
        if max_y != 1:
            max_y += 1
        if max_x > 1:
            origin_x = floor(screen_w / max_x)
        if max_y > 1:
            origin_y = floor(screen_h / max_y)
        scale_x = origin_x
        scale_y = origin_y
        if scale_x < 100:
            scale_x += 100
        if scale_y < 100:
            scale_y += 100
        for hub in hubs.values():
            hub.x *= scale_x
            hub.x += origin_x
            hub.y *= scale_y
            hub.y += origin_y

    @staticmethod
    def get_color(color: tuple[int, ...]) -> tuple[int, ...]:
        """Return a lighter color from a base rgb."""
        r, g, b, *t = color
        return (
            int(r + (255 - r) * 0.35),
            int(g + (255 - g) * 0.35),
            int(b + (255 - b) * 0.35),
            255
        )

    @staticmethod
    def get_start_hub(hubs: dict[str, Hub]) -> Hub:
        """Return the start of the Hubs in the grap."""
        start: Hub
        for hub in hubs.values():
            if hub.type == HubType.START:
                start = hub
        return start

    @staticmethod
    def get_drone_by_id(drones: list[Drone], id: int) -> Drone:
        """Get a Drone object by id."""
        drone_obj: Drone
        for drone in drones:
            if drone.id == id:
                drone_obj = drone
        return drone_obj

    @staticmethod
    def get_middle_point(hub_a: Hub, hub_b: Hub) -> tuple[float, ...]:
        """Return the coodinate of the point in the middle of 2 Hubs."""
        x_a, y_a = hub_a.coordinate
        x_b, y_b = hub_b.coordinate
        middle_x = (x_a + x_b) / 2
        middle_y = (y_a + y_b) / 2
        return middle_x, middle_y
