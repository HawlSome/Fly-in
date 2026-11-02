#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/01 14:12:06 by varandri            #+#    #+#            #
#   Updated: 2026/11/02 15:43:58 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module to simulate the drones throught the graph."""
from classes import Drone, Hub
from enums import HubType
from pathfinder import PathFinder
import heapq


class Simulator:
    def __init__(self, *, drones: list[Drone], hubs: dict[str, Hub]) -> None:
        """Initialize the instance of the actual class."""
        self.__hubs = hubs
        self.__drones = drones
        self.__path = self.__path_finder.get_path(origin=self.__start)
        self.__drone_moves: dict[int, list[tuple[str, int]]] = {
            drone.id: [] for drone in self.__drones
        }

    @property
    def __start(self) -> Hub:
        """Return the start of the graph."""
        start: Hub
        for _, hub in self.__hubs.items():
            if hub.type == HubType.START:
                start = hub
        return start

    @property
    def __end(self) -> Hub:
        """Return the end of the graph."""
        end: Hub
        for _, hub in self.__hubs.items():
            if hub.type == HubType.END:
                end = hub
        return end

    @property
    def __path_finder(self) -> PathFinder:
        """Return a pathfinder instance."""
        end = self.__end
        path_finder = PathFinder(hubs=self.__hubs, dest=end)
        return path_finder

    def __move_path(
        self, drone: Drone,
        hub_track: dict[str, dict[int, int]]
    ) -> None:
        cost, path = self.__path
        hub = self.__hubs[path.pop(0)]
        cost -= hub.move_cost
        turn = 0
        while path:
            hub = self.__hubs[path[0]]
            track = hub_track[hub.name].get(turn)
            turn += hub.move_cost
            if track is not None and track > hub.metadata.max_drones:
                pass
            if track:
                hub_track[hub.name][turn] += turn
            else:
                hub_track[hub.name][turn] = turn
            self.__drone_moves[drone.id].append((hub.name, turn))
            path.pop(0)

    def __simulate(self) -> None:
        """Simulate the drones fly."""
        hub_track: dict[str, dict[int, int]] = {
            name: {} for name in self.__hubs.keys()
        }
        link_track: dict[tuple[str, str], dict[int, int]] = {
        }
        first_drone = self.__drones[0]
        drones = self.__drones[1:]
        self.__move_path(drone=first_drone, hub_track=hub_track)
        pass

    def test(self) -> None:
        self.__simulate()
        print(self.__drone_moves[1])
