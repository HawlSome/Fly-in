# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/10/24 11:03:01 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
# from enums import HubStatus
import random
from sys import maxsize
import heapq


class PathFinder:
    """A classs that represents the pathfinder."""

    def __init__(self) -> None:
        """Initialize the instance of this class."""
        self.__single_path: dict[Hub, tuple[int, int]] = {}
        self.__multiple_path: list[tuple[list[Hub], int]] = []

    def __get_optimal_choice(
        self, choices_heap: dict[Hub, tuple[int, int]]
    ) -> dict[Hub, tuple[int, int]]:
        return choices_heap

    def __dijkstra(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub,
        ignore: Hub | None
    ) -> None:
        minsize = -maxsize
        hub_cost = {hub: (maxsize, minsize) for hub in hubs}
        hub_cost[origin] = (0, int(origin.priority))
        hub_to_visit = [(origin, 0, int(origin.priority))]
        while hub_to_visit:
            hub, cost, priority = heapq.heappop(hub_to_visit)
            for nxt in hub.next_hub:
                hub, _ = nxt
                if hub == ignore:
                    continue
                if (
                    hub_cost[hub][0] >= cost + hub.move_cost and
                    hub_cost[hub][1] <= priority + int(hub.priority)
                ):
                    hub_cost[hub] = (
                        cost + hub.move_cost, priority + int(hub.priority)
                    )
                heapq.heappush(hub_to_visit, (hub,) + hub_cost[hub])
        pass

    def __yens(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub, nb_drones: int
    ) -> None:
        pass

    def get_path(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub
    ) -> tuple[list[Hub], int]:
        """Return the best path and its total cost."""
        ignore: Hub | None = None
        if self.__multiple_path:
            path = random.choice(self.__multiple_path)[0]
            ignore = random.choice(path[1:])
        self.__dijkstra(hubs=hubs, origin=origin, dest=dest, ignore=ignore)
        path = list(self.__single_path.keys())
        total_cost: int = 0
        for hub, cost_and_priority in self.__single_path.items():
            cost, priority = cost_and_priority
            total_cost += cost
        return (path, total_cost)
