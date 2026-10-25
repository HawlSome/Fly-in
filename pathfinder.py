# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/10/25 10:49:19 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
# from enums import HubStatus
from sys import maxsize
import heapq


class PathFinder:
    """A classs that represents the pathfinder."""

    def __init__(self, origin: Hub, dest: Hub, hubs: list[Hub]) -> None:
        """Initialize the instance of this class."""
        self.__origin: Hub = origin
        self.__dest = dest
        self.__hubs = hubs
        self.__multiple_path: list[dict[int, list[Hub]]] = []
        self.__dijkstra(
            origin=self.__origin, dest=self.__dest, hubs=self.__hubs
        )

    def __path(
        self, hub_costs: dict[Hub, tuple[int, int]],
        origin: Hub, dest: Hub
    ) -> list[Hub]:
        path: list[Hub] = []
        hub: Hub = dest
        path.append(hub)
        while hub_costs:
            path.insert(0, hub)
            actual_cost, _ = hub_costs.pop(hub)
            prev_hub = [
                prev for prev, _ in hub.prev_hub
                if actual_cost - hub.move_cost == hub_costs[prev][0]
            ]
            if not prev_hub:
                break
            hub = prev_hub[0]
        return path

    def __dijkstra(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub,
        ignore: Hub | None = None
    ) -> None:
        minsize = -maxsize
        hub_cost = {hub: (maxsize, minsize) for hub in hubs}
        hub_cost[origin] = (0, int(origin.priority))
        hub_to_visit = [(origin, 0, int(origin.priority))]
        while hub_to_visit:
            hub, cost, priority = heapq.heappop(hub_to_visit)
            if (cost, priority) != hub_cost[hub]:
                continue
            if hub == dest:
                break
            for nxt in hub.next_hub:
                hub, _ = nxt
                if hub == ignore:
                    continue
                new_cost = cost + hub.move_cost
                new_priority = priority + int(hub.priority)
                if (new_cost, -new_priority) < (cost, -priority):
                    hub_cost[hub] = (new_cost, new_priority)
                    heapq.heappush(hub_to_visit, (hub,) + hub_cost[hub])
        dest_cost, _ = hub_cost[dest]
        if dest_cost == maxsize:
            raise ValueError(
                f"The graph doesnt end with the end_hub '{dest.name}'."
            )
            path = self.__path(hub_cost, origin, dest)
        self.__multiple_path.append({hub_cost[dest]: path})

    def __yens(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub, nb_drones: int
    ) -> None:
        pass

    def get_paths(self) -> list[list[dict[int, list[Hub]]]]:
        """Return the paths found."""
        return self.__multiple_path
