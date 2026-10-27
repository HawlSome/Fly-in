# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/10/27 13:20:16 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
# from enums import HubStatus
from sys import maxsize
import heapq


class PathFinder:
    """A classs that represents the pathfinder."""

    def __init__(self, origin: Hub, dest: Hub, hubs: dict[str, Hub]) -> None:
        """Initialize the instance of this class."""
        self.__origin: Hub = origin
        self.__dest = dest
        self.__hubs = hubs
        self.__multiple_path: list[dict[int, list[str]]] = []
        self.__dijkstra(
            origin=self.__origin, dest=self.__dest, hubs=self.__hubs
        )

    def __path(
        self, hub_costs: dict[str, tuple[int, int]],
        origin: Hub, dest: Hub
    ) -> list[str]:
        path: list[str] = []
        hub: Hub = dest
        while hub_costs:
            path.insert(0, hub.name)
            actual_cost, _ = hub_costs.pop(hub.name)
            prev_hub: Hub | None = None
            for prev, _ in hub.neighnor:
                if prev.name not in hub_costs:
                    continue
                if actual_cost - hub.move_cost == hub_costs[prev.name][0]:
                    prev_hub = prev
            if not prev_hub:
                break
            hub = prev_hub
        return path

    def __dijkstra(
        self, *, hubs: dict[str, Hub], origin: Hub, dest: Hub,
        ignore: Hub | None = None
    ) -> None:
        minsize = -maxsize
        hub_relaxation = {hub: (maxsize, minsize) for hub in hubs}
        hub_relaxation[origin.name] = (0, int(origin.priority))
        hub_to_visit = [(origin, 0, int(origin.priority))]
        if not origin.neighnor:
            raise ValueError(
                f"start_hub '{origin.name}' has no forward link"
            )
        while hub_to_visit:
            start, start_cost, start_priority = heapq.heappop(hub_to_visit)
            if start == dest:
                break
            if (start_cost, start_priority) != hub_relaxation[start.name]:
                continue
            for nghbr, _ in start.neighnor:
                nghbr_cost, nghbr_priority = hub_relaxation[nghbr.name]
                if nghbr == ignore or not nghbr.move_cost:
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
                        hub_to_visit, (nghbr, relax_cost, -relax_priority)
                    )
        dest_cost, _ = hub_relaxation[dest.name]
        if dest_cost == maxsize:
            return
        path = self.__path(hub_relaxation, origin, dest)
        self.__multiple_path.append({dest_cost: path})

    def __yens(
        self, *, hubs: list[Hub], origin: Hub, dest: Hub, nb_drones: int
    ) -> None:
        pass

    def get_paths(self) -> list[dict[int, list[str]]]:
        """Return the paths found."""
        return self.__multiple_path
