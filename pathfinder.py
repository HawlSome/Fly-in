# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/10/29 13:18:33 by varandri           ###   ########.fr      #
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
        self.__multiple_path: dict[tuple[str, ...], int] = {}
        self.__yens(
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
            for prev, _ in hub.neighbor:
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
        ignore: tuple[Hub, Hub] | None = None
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
            # if (start_cost, start_priority) != hub_relaxation[start.name]:
            #     continue
            for nghbr, _ in start.neighbor:
                nghbr_cost, nghbr_priority = hub_relaxation[nghbr.name]
                if ignore and start == ignore[0] and nghbr == ignore[1]:
                    continue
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
                        hub_to_visit, (relax_cost, -relax_priority, nghbr)
                    )
        dest_cost, _ = hub_relaxation[dest.name]
        if dest_cost == maxsize:
            return
        path = self.__path(hub_relaxation, origin, dest)
        self.__multiple_path[tuple(path)] = dest_cost

    def __yens(
        self, *, hubs: dict[str, Hub], origin: Hub, dest: Hub
    ) -> None:
        self.__dijkstra(hubs=hubs, origin=origin, dest=dest)
        path_costs: list[int] = list(self.__multiple_path.values())
        if not len(path_costs):
            return
        first_path = list([
            path for path, val in self.__multiple_path.items()
            if val == path_costs[0]
        ][0])[1:-1]
        while len(first_path) > 1:
            to_ignore = (hubs[first_path[0]], hubs[first_path[1]])
            first_path = first_path[1:]
            self.__dijkstra(
                hubs=hubs, origin=origin, dest=dest, ignore=to_ignore
            )

    def get_paths(self) -> dict[tuple[str, ...], int]:
        """Return the paths found."""
        return self.__multiple_path
