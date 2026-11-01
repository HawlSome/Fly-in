#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/11/01 14:03:53 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
# from enums import HubStatus
from sys import maxsize
import heapq


class PathFinder:
    """A classs that represents the pathfinder."""

    def __init__(self, dest: Hub, hubs: dict[str, Hub]) -> None:
        """Initialize the instance of this class."""
        self.__dest = dest
        self.__hubs = hubs
        self.__path: dict[int, list[str]] = {}

    def __retrace_path(
        self, hub_relaxation: dict[str, tuple[int, int]],
        dest: Hub
    ) -> list[str]:
        path: list[str] = []
        hub: Hub = dest
        while hub_relaxation:
            path.insert(0, hub.name)
            actual_cost, _ = hub_relaxation.pop(hub.name)
            prev_hub: Hub | None = None
            for prev, _ in hub.neighbor:
                if prev.name not in hub_relaxation:
                    continue
                if actual_cost - hub.move_cost == hub_relaxation[prev.name][0]:
                    prev_hub = prev
            if not prev_hub:
                break
            hub = prev_hub
        return path

    def __dijkstra(
        self, *, hubs: dict[str, Hub], origin: Hub, dest: Hub,
    ) -> None:
        minsize = -maxsize
        hub_relaxation = {hub: (maxsize, minsize) for hub in hubs}
        hub_relaxation[origin.name] = (0, int(origin.priority))
        hub_to_visit = [(0, int(origin.priority), origin)]
        if not origin.neighbor:
            raise ValueError(
                f"start_hub '{origin.name}' has no forward link"
            )
        while hub_to_visit:
            start_cost, start_priority, start = heapq.heappop(hub_to_visit)
            if start == dest:
                break
            if (
                (start_cost, -start_priority) !=
                (hub_relaxation[start.name][0], -hub_relaxation[start.name][1])
            ):
                continue
            for nghbr, _ in start.neighbor:
                nghbr_cost, nghbr_priority = hub_relaxation[nghbr.name]
                if not nghbr.move_cost:
                    continue
                if nghbr == origin:
                    continue
                relax_cost = start_cost + nghbr.move_cost
                relax_priority = start_priority + int(nghbr.priority)
                if (
                    (relax_cost, -relax_priority) <
                    (nghbr_cost, -nghbr_priority)
                ):
                    hub_relaxation[nghbr.name] = (relax_cost, relax_priority)
                    heapq.heappush(
                        hub_to_visit, (relax_cost, relax_priority, nghbr)
                    )
        dest_cost, _ = hub_relaxation[dest.name]
        if dest_cost == maxsize:
            return
        path = self.__retrace_path(hub_relaxation, dest)
        self.__path[dest_cost] = path

    def get_paths(self, *, origin: Hub) -> dict[int, list[str]]:
        """Return the paths found."""
        self.__dijkstra(hubs=self.__hubs, origin=origin, dest=self.__dest)
        return self.__path
