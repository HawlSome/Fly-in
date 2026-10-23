# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/10/24 00:13:43 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
from enums import HubStatus
import random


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
        hubs = hubs[:]
        actual_hub = origin
        while hubs:
            choices_heap: dict[Hub, tuple[int, int]] = {}
            for nxt in actual_hub.next_hub:
                hub, max_link = nxt
                if hub == ignore or hub.status == HubStatus.OCCUPIED:
                    continue
                choices_heap[hub] = (hub.move_cost, int(hub.priority))
                best_choice = min(
                    choices_heap,
                    key=lambda k: choices_heap[k][0] - choices_heap[k][1]
                )
                self.__single_path[best_choice] = choices_heap[best_choice]
            hubs.remove(actual_hub)
        if dest not in self.__single_path:
            raise ValueError("The end_hub is not connected to any Hub.")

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
            ignore = random.choice(path)
        self.__dijkstra(hubs=hubs, origin=origin, dest=dest, ignore=ignore)
        path = list(self.__single_path.keys())
        total_cost: int = 0
        for hub, cost_and_priority in self.__single_path.items():
            cost, priority = cost_and_priority
            total_cost += cost
        return (path, total_cost)
