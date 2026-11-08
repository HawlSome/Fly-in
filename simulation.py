#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/01 14:12:06 by varandri            #+#    #+#            #
#   Updated: 2026/11/08 07:06:09 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module to simulate the drones throught the graph."""
from classes import Drone, Hub
from enums import HubType
from pathfinder import PathFinder
from copy import deepcopy
from typing import Any
from errors import CapacityError, PathError


class Simulator:
    """A Class for the simulation."""

    def __init__(self, *, drones: list[Drone], hubs: dict[str, Hub]) -> None:
        """Initialize the instance of the actual class."""
        self.__hubs = hubs
        self.__drones = drones
        self.__turns = {drone.id: 0 for drone in self.__drones}
        self.__starts = {drone.id: 0 for drone in self.__drones}
        self.__path = self.__path_finder.get_path(origin=self.__graph_start)
        self.__valid_paths: list[tuple[int, int, list[str]]] = []
        self.__drone_moves: dict[int, list[tuple[str, int]]] = {
            drone.id: [] for drone in self.__drones
        }

    @property
    def __graph_start(self) -> Hub:
        """Return the start of the graph."""
        start: Hub
        for _, hub in self.__hubs.items():
            if hub.type == HubType.START:
                start = hub
        return start

    @property
    def __graph_end(self) -> Hub:
        """Return the end of the graph."""
        end: Hub
        for _, hub in self.__hubs.items():
            if hub.type == HubType.END:
                end = hub
        return end

    @property
    def __path_finder(self) -> PathFinder:
        """Return a pathfinder instance."""
        end = self.__graph_end
        path_finder = PathFinder(hubs=self.__hubs, dest=end)
        return path_finder

    def __set_to_original_track(
        self, *, original_track: dict[str, Any]
    ) -> None:
        for name, hub in self.__hubs.items():
            hub_track, link_track = original_track[name]
            hub.hub_track = hub_track
            hub.link_track = link_track

    def __set_start_hub_track(
        self, *, move_turn: list[tuple[str, int]],
        drone_id: int
    ) -> None:
        for hub, turn in move_turn:
            if "-" in hub:
                continue
            if self.__hubs[hub].type == HubType.START:
                for i in range(0, turn + 1):
                    if (hub, i) not in self.__drone_moves[drone_id]:
                        self.__drone_moves[drone_id].append((hub, i))
                    if self.__hubs[hub].hub_track.get(i) is None:
                        self.__hubs[hub].hub_track[i] = 1
                    else:
                        self.__hubs[hub].hub_track[i] += 1

    def __move_through_path(
        self, drone: Drone, chosen_path: tuple[int, list[str]],
        check_mode: bool = False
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
            if hub.move_cost == 2:
                self.__drone_moves[drone.id].append(
                    ((f"{past_hub.name}-{hub.name}"), turn - 1)
                )
            self.__drone_moves[drone.id].append((hub.name, turn))
            i += 1
        if not status or check_mode:
            self.__turns[drone.id] = 0
            self.__set_to_original_track(original_track=original_tracks)
        self.__set_start_hub_track(
            drone_id=drone.id, move_turn=self.__drone_moves[drone.id][:]
        )
        return status

    def __simulate(self) -> None:
        """Simulate the drones fly."""
        first_drone = self.__drones[0]
        drones = self.__drones[1:]
        path = self.__path
        if not path[1]:
            raise PathError(
                f"No Path leads to the end '{self.__graph_end.name}'."
            )
        if self.__move_through_path(drone=first_drone, chosen_path=path):
            self.__valid_paths.append((self.__starts[first_drone.id], ) + path)
        for drone in drones:
            status = self.__move_through_path(
                drone=drone, chosen_path=path, check_mode=True
            )
            while not status:
                self.__starts[drone.id] += 1
                path = self.__path_finder.get_path(
                    origin=self.__graph_start, turn=self.__starts[drone.id]
                )
                if not path[0]:
                    continue
                status = self.__move_through_path(
                    drone=drone, chosen_path=path, check_mode=True
                )
            status = self.__move_through_path(drone=drone, chosen_path=path)
            if (
                ((self.__starts[first_drone.id], ) + path)
                not in self.__valid_paths
            ):
                self.__valid_paths.append(
                    (self.__starts[first_drone.id], ) + path
                )

    def run_simulation(self) -> None:
        """Run the simulation of the drones."""
        turn_track: dict[int, Any] = {}
        self.__simulate()
        print()
        print(self.__turns)
        print()
        for drone, moves in self.__drone_moves.items():
            for hub, turn in moves:
                if turn_track.get(turn) is None:
                    turn_track[turn] = {}
                if turn_track[turn].get(hub) is None:
                    turn_track[turn][hub] = []
                turn_track[turn][hub].append(drone)
        for turn in turn_track:
            for track, drone in turn_track[turn].items():
                for d in drone:
                    print(f"D{d}-{track}", end=" ")
            print()

    # def test(self) -> None:
    #     """Test the simulation."""
    #     # print(self.__drone_moves)
    #     self.__simulate()
    #     print(self.__path)
    #     print()
    #     for move in self.__drone_moves.values():
    #         print(move)
    #         print()
    #     # print(self.__starts)
    #     # print()
    #     # print(self.__drone_moves)
    #     # print()
    #     # # print(self.__drone_moves[2])
    #     print(self.__turns)
    #     print()
    #     # print(self.__valid_paths)
    #     # another_path = self.__path_finder.get_path(
    #     #     origin=self.__hubs['conv_restricted7'], turn=7
    #     # )
    #     # print(another_path)
