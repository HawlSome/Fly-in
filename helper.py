# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   helper.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/18 14:01:36 by varandri            #+#    #+#            #
#   Updated: 2026/11/18 19:18:58 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains all needed methods accross the project."""
from classes import Hub


class Helper:
    """A helper class that bundles all the helper methods."""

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
            scale_x = 200
        if scale_y < 100:
            scale_y = 200
        for hub in hubs.values():
            hub.x *= scale_x
            hub.x += origin_x
            hub.y *= scale_y
            hub.y += origin_y
