#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/01 14:12:06 by varandri            #+#    #+#            #
#   Updated: 2026/11/03 15:10:57 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module to simulate the drones throught the graph."""
from classes import Drone, Hub
from enums import HubType
from pathfinder import PathFinder


class Simulator:
    """A Class for the simulation."""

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
        self, drone: Drone, chosen_path: tuple[int, list[str]]
    ) -> int:
        cost, path = chosen_path
        hub = self.__hubs[path[0]]
        cost -= hub.move_cost
        turn = 0
        i = 1
        while i < len(path):
            past_hub = hub
            past_turn = turn
            turn += hub.move_cost
            hub = self.__hubs[path[i]]
            track = hub.hub_track.get(turn)
            if track:
                hub.hub_track[turn] += 1
            else:
                hub.hub_track[turn] = 1
            if track is not None and track > hub.metadata.max_drones:
                return 0
            link = past_hub.link_track.get(hub.name)
            if not link:
                past_hub.link_track[hub.name] = {}
            if hub.move_cost == 2:
                past_turn -= 1
            link_track = past_hub.link_track[hub.name].get(past_turn)
            if not link_track:
                past_hub.link_track[hub.name][past_turn] = 1
            else:
                past_hub.link_track[hub.name][past_turn] += 1
            if link_track and link_track > past_hub.neighbor[hub.name]:
                return 0
            self.__drone_moves[drone.id].append((hub.name, turn))
            i += 1
        return 1

    def __simulate(self) -> None:
        """Simulate the drones fly."""
        first_drone = self.__drones[0]
        path = self.__path
        self.__move_path(drone=first_drone, chosen_path=path)
        pass

    def test(self) -> None:
        """Test the simulation."""
        self.__simulate()
        print(self.__drone_moves[1])
        print()
        another_path = self.__path_finder.get_path(
            origin=self.__hubs['start'], turn=1
        )
        print(another_path)
