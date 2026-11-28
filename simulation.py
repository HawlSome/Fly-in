#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   simulation.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/01 14:12:06 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 18:41:15 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module to simulate the drones throught the graph."""
from classes import Drone, Hub
from pydantic import BaseModel, Field, PrivateAttr
from enums import HubType
from pathfinder import PathFinder
from typing import Any
from errors import CapacityError, PathError


class Simulator(BaseModel):
    """A Class for the simulation."""

    drones: list[Drone] = Field(...)
    hubs: dict[str, Hub] = Field(...)
    __path: tuple[int, list[str]] = PrivateAttr()
    __starts: dict[int, int] = PrivateAttr(default_factory=dict)
    __drone_moves: dict[int, list[tuple[str, int]]] = PrivateAttr(
        default_factory=dict
    )

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        self.__starts = {drone.id: 0 for drone in self.drones}
        self.__path = self.__path_finder.get_path(origin=self.__graph_start)
        self.__drone_moves: dict[int, list[tuple[str, int]]] = {
            drone.id: [] for drone in self.drones
        }

    @property
    def __graph_start(self) -> Hub:
        """Return the start of the graph."""
        start: Hub
        for _, hub in self.hubs.items():
            if hub.type == HubType.START:
                start = hub
        return start

    @property
    def __graph_end(self) -> Hub:
        """Return the end of the graph."""
        end: Hub
        for _, hub in self.hubs.items():
            if hub.type == HubType.END:
                end = hub
        return end

    @property
    def __path_finder(self) -> PathFinder:
        """Return a pathfinder instance."""
        end = self.__graph_end
        path_finder = PathFinder(hubs=self.hubs, dest=end)
        return path_finder

    def __set_start_hub_track(
        self, *, move_turn: list[tuple[str, int]],
        drone_id: int
    ) -> None:
        """Record how long a drone occupies the start hub."""
        for hub, turn in move_turn:
            if "-" in hub:
                continue
            if self.hubs[hub].type == HubType.START:
                for i in range(0, turn + 1):
                    if (hub, i) not in self.__drone_moves[drone_id]:
                        self.__drone_moves[drone_id].append((hub, i))
                    if self.hubs[hub].hub_track.get(i) is None:
                        self.hubs[hub].hub_track[i] = 1
                    else:
                        self.hubs[hub].hub_track[i] += 1

    def __move_through_path(
        self, drone: Drone, chosen_path: tuple[int, list[str]],
        check_mode: bool = False
    ) -> int:
        """Move or capacity-check a drone along a chosen path."""
        self.__drone_moves[drone.id].clear()
        status = 1
        cost, path = chosen_path
        if not path:
            return 0
        hub = self.hubs[path[0]]
        cost -= hub.move_cost
        turn = self.__starts[drone.id]
        self.__drone_moves[drone.id].append((hub.name, turn))
        i = 1
        while i < len(path):
            past_hub = hub
            hub = self.hubs[path[i]]
            try:
                drone.move(
                    origin=past_hub, dest=hub,
                    turn=turn, check_mode=check_mode
                )
            except CapacityError:
                status = 0
                break
            turn += hub.move_cost
            if hub.move_cost == 2:
                self.__drone_moves[drone.id].append(
                    ((f"{past_hub.name}-{hub.name}"), turn - 1)
                )
            self.__drone_moves[drone.id].append((hub.name, turn))
            i += 1
        self.__set_start_hub_track(
            drone_id=drone.id, move_turn=self.__drone_moves[drone.id][:]
        )
        return status

    def __move_all_drones(self) -> None:
        """Find all path for all drones and make them move."""
        first_drone = self.drones[0]
        drones = self.drones[1:]
        path = self.__path
        if not path[1]:
            raise PathError(
                f"No Path leads to the end '{self.__graph_end.name}'."
            )
        self.__move_through_path(drone=first_drone, chosen_path=path)
        for drone in drones:
            start_path: dict[int, tuple[int, list[str]]] = {}
            self.__starts[drone.id] = max(self.__starts.values())
            path = self.__path_finder.get_path(
                    origin=self.__graph_start, turn=self.__starts[drone.id]
                )
            status = self.__move_through_path(
                drone=drone, chosen_path=path, check_mode=True
            )
            if status:
                start_path[self.__starts[drone.id]] = path
            status = False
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
            start_path[self.__starts[drone.id]] = path
            chosen_start_path = min(
                start_path, key=lambda x: (
                    start_path[x][0] + x, x
                )
            )
            path = start_path[chosen_start_path]
            self.__starts[drone.id] = chosen_start_path
            self.__move_through_path(drone=drone, chosen_path=path)

    def track_drones_move(self, arg: bool = False) -> dict[int, Any]:
        """Run the simulation of the drones."""
        turn_track: dict[int, Any] = {}
        self.__move_all_drones()
        for drone, moves in self.__drone_moves.items():
            for hub, turn in moves:
                if turn_track.get(turn) is None:
                    turn_track[turn] = {}
                if turn_track[turn].get(hub) is None:
                    turn_track[turn][hub] = []
                turn_track[turn][hub].append(drone)
        for turn in turn_track:
            for hub, drone in turn_track[turn].items():
                for d in drone:
                    if (
                        "-" not in hub and
                        self.hubs[hub].type == HubType.START
                    ):
                        continue
                    if not arg:
                        print(f"D{d}-{hub}", end=" ")
                    else:
                        cap = len(drone)
                        mx = 1
                        if "-" in hub:
                            a, b = hub.split("-")
                            mx = self.hubs[a].neighbor[b]
                        else:
                            mx = self.hubs[hub].metadata.max_drones
                        print(
                            f"{'Zone' if '-' not in hub else 'Connection'} {hub}: {cap}/{mx}"
                            , end="  "
                        )
            print()
        return turn_track
