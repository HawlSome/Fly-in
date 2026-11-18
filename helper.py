# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   helper.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/18 14:01:36 by varandri            #+#    #+#            #
#   Updated: 2026/11/18 14:51:48 by varandri           ###   ########.fr      #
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
    def get_min_x(hubs: dict[str, Hub]) -> int:
        """Return the minimal x coordinate among hubs."""
        min_x = 0
        hub = min(hubs, key=lambda name: hubs[name].x)
        min_x = hubs[hub].x
        return min_x

    @staticmethod
    def get_min_y(hubs: dict[str, Hub]) -> int:
        """Return the minimal y coordinate among hubs."""
        min_y = 0
        hub = min(hubs, key=lambda name: hubs[name].y)
        min_y = hubs[hub].y
        return min_y
