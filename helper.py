# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   helper.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/18 14:01:36 by varandri            #+#    #+#            #
#   Updated: 2026/11/18 17:29:57 by varandri           ###   ########.fr      #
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
        min_x = Helper.__get_min_x(hubs)
        min_y = Helper.__get_min_y(hubs)
        max_x = Helper.__get_max_x(hubs)
        max_y = Helper.__get_max_y(hubs)
        if max_x != 1:
            max_x += 1
        if max_y != 1:
            max_y += 1
        x_scale = floor(1920 / 2)
        y_scale = floor(1080 / 2)
        if max_x > 1:
            x_scale = 1920 // max_x
        if max_y > 1:
            y_scale = 1080 // max_y
        x_i = 1
        y_i = 1
        for hub in hubs.values():
            hub.x += -min_x
            hub.x += x_i * x_scale
            hub.y += -min_y
            hub.y += y_i * y_scale
            if x_i < max_x:
                x_i += 1
            if y_i < max_y:
                y_i += 1
