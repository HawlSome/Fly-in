#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/01 14:12:06 by varandri            #+#    #+#            #
#   Updated: 2026/11/05 14:28:57 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module to simulate the drones throught the graph."""
from classes import Drone, Hub
from enums import HubType
from pathfinder import PathFinder
from copy import deepcopy
from typing import Any
from errors import CapacityError


class Simulator:
    """A Class for the simulation."""

    def __init__(self, *, drones: list[Drone], hubs: dict[str, Hub]) -> None:
        """Initialize the instance of the actual class."""
        self.__hubs = hubs
        self.__drones = drones
        self.__turns = {drone.id: 0 for drone in self.__drones}
        self.__starts = {drone.id: 0 for drone in self.__drones}
        self.__path = self.__path_finder.get_path(origin=self.__start)
        self.__valid_paths: list[tuple[int, int, list[str]]] = []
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

    def __set_to_original_track(
        self, *, original_track: dict[str, Any]
    ) -> None:
        for name, hub in self.__hubs.items():
            hub_track, link_track = original_track[name]
            hub.hub_track = hub_track
            hub.link_track = link_track

    def __move_through_path(
        self, drone: Drone, chosen_path: tuple[int, list[str]],
        check_path: bool = False
    ) -> int:
        original_tracks = {
            name: (deepcopy(hub.hub_track), deepcopy(hub.link_track))
            for name, hub in self.__hubs.items()
        }
        self.__drone_moves[drone.id].clear()
        status = 1
        cost, path = chosen_path
        hub = self.__hubs[path[0]]
        cost -= hub.move_cost
        self.__turns[drone.id] = 0
        turn = self.__starts[drone.id]
        self.__drone_moves[drone.id].append((hub.name, turn))
        i = 1
        while i < len(path):
            past_hub = hub
            hub = self.__hubs[path[i]]
            try:
                drone.move(origin=past_hub, dest=hub, turn=turn)
            except CapacityError:
                status = 0
                break
            turn += hub.move_cost
            self.__turns[drone.id] = turn
            self.__drone_moves[drone.id].append((hub.name, turn))
            i += 1
        if not status or check_path:
            self.__turns[drone.id] = 0
            self.__set_to_original_track(original_track=original_tracks)
        return status

    def __simulate(self) -> None:
        """Simulate the drones fly."""
        first_drone = self.__drones[0]
        drones = self.__drones[1:]
        path = self.__path
        if not path[1]:
            raise ValueError("No Path to the exit was found.")
        if self.__move_through_path(drone=first_drone, chosen_path=path):
            self.__valid_paths.append((self.__starts[first_drone.id], ) + path)
        for drone in drones:
            status = self.__move_through_path(
                drone=drone, chosen_path=path, check_path=True
            )
            # existing_path = self.__valid_paths[:]
            while not status:
                # while existing_path:
                #     start, cost, hub_path = existing_path.pop(0)
                #     path = (cost, hub_path)
                #     start_save = self.__starts[drone.id]
                #     self.__starts[drone.id] = start
                #     status = self.__move_through_path(
                #         drone=drone, chosen_path=path, check_path=True
                #     )
                #     if status:
                #         break
                #     self.__starts[drone.id] = start_save
                self.__starts[drone.id] += 1
                path = self.__path_finder.get_path(
                    origin=self.__start, turn=self.__starts[drone.id]
                )
                if not path[0]:
                    continue
                status = self.__move_through_path(
                    drone=drone, chosen_path=path, check_path=True
                )
            status = self.__move_through_path(drone=drone, chosen_path=path)
            if (
                ((self.__starts[first_drone.id], ) + path)
                not in self.__valid_paths
            ):
                self.__valid_paths.append(
                    (self.__starts[first_drone.id], ) + path
                )

    def test(self) -> None:
        """Test the simulation."""
        # print(self.__drone_moves)
        self.__simulate()
        # print(self.__path)
        # print()
        # print(self.__starts)
        # print()
        # print(self.__drone_moves)
        # print()
        # # print(self.__drone_moves[2])
        print(self.__turns)
        print()
        # print(self.__valid_paths)
        # another_path = self.__path_finder.get_path(
        #     origin=self.__hubs['conv_restricted7'], turn=7
        # )
        # print(another_path)
