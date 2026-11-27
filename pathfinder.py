#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 01:59:30 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from pydantic import BaseModel, PrivateAttr, Field, ConfigDict
from typing import Any
from classes import Hub, Drone
from sys import maxsize
import heapq
from errors import CapacityError, PathError


class PathFinder(BaseModel):
    """A classs that represents the pathfinder."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    dest: Hub = Field(...)
    hubs: dict[str, Hub] = Field(...)
    __dummy_drone: Drone = PrivateAttr(default_factory=Drone)
    __path: tuple[int, list[str]] = PrivateAttr()

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        self.__dummy_drone = Drone(id=0)
        self.__path = (0, [])

    def __retrace_path(
        self, hub_relaxation: dict[str, tuple[int, int]],
        dest: Hub
    ) -> list[str]:
        """Reconstruct a hub-name path from relaxation data."""
        path: list[str] = []
        hub: Hub = dest
        while hub_relaxation:
            path.insert(0, hub.name)
            actual_cost, actual_priority = hub_relaxation.pop(hub.name)
            prev_hub: Hub | None = None
            for name, _ in hub.neighbor.items():
                prev = self.hubs[name]
                if prev.name not in hub_relaxation:
                    continue
                if (
                    actual_cost - hub.move_cost == hub_relaxation[prev.name][0]
                    and actual_priority - int(hub.priority)
                    == hub_relaxation[prev.name][1]
                ):
                    prev_hub = prev
            if not prev_hub:
                break
            hub = prev_hub
        return path

    def __dijkstra(
        self, *, hubs: dict[str, Hub], origin: Hub, dest: Hub, turn: int = 0
    ) -> None:
        """Find a capacity-aware path from origin to destination."""
        minsize = -maxsize
        hub_relaxation = {hub_name: (maxsize, minsize) for hub_name in hubs}
        hub_relaxation[origin.name] = (0, int(origin.priority))
        hub_to_visit = [(0, int(origin.priority), origin)]
        if not origin.neighbor:
            raise PathError(
                f"start_hub '{origin.name}' has no forward link"
            )
        while hub_to_visit:
            start_cost, start_priority, start = heapq.heappop(hub_to_visit)
            if start == dest:
                break
            if (
                (start_cost, start_priority) >
                (hub_relaxation[start.name][0], -hub_relaxation[start.name][1])
            ):
                continue
            for name in start.neighbor:
                nghbr = hubs[name]
                nghbr_cost, nghbr_priority = hub_relaxation[nghbr.name]
                if not nghbr.move_cost or nghbr == origin:
                    continue
                relax_cost = start_cost + nghbr.move_cost
                relax_priority = -start_priority + int(nghbr.priority)
                if (
                    (relax_cost, -relax_priority) <
                    (nghbr_cost, -nghbr_priority)
                ):
                    actual_turn = turn + start_cost
                    try:
                        self.__dummy_drone.move(
                            origin=start, dest=nghbr, turn=actual_turn,
                            check_mode=True
                        )
                    except CapacityError:
                        continue
                    hub_relaxation[nghbr.name] = (relax_cost, relax_priority)
                    heapq.heappush(
                        hub_to_visit, (relax_cost, -relax_priority, nghbr)
                    )
        dest_cost, _ = hub_relaxation[dest.name]
        if dest_cost == maxsize:
            return
        path = self.__retrace_path(hub_relaxation, dest)
        self.__path = (dest_cost, path)

    def get_path(self, *, origin: Hub, turn: int = 0) -> tuple[int, list[str]]:
        """Return the paths found."""
        self.__dijkstra(
            hubs=self.hubs, origin=origin,
            dest=self.dest, turn=turn
        )
        return self.__path
