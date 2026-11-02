#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   pathfinder.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 18:50:23 by varandri            #+#    #+#            #
#   Updated: 2026/11/02 16:56:29 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that contains the Pathfinder class."""
from classes import Hub
# from enums import HubStatus
from sys import maxsize
import heapq
from enums import ZoneType
from typing import Any


class PathFinder:
    """A classs that represents the pathfinder."""

    def __init__(self, dest: Hub, hubs: dict[str, Hub]) -> None:
        """Initialize the instance of this class."""
        self.__dest = dest
        self.__hubs = hubs
        self.__path: tuple[int, list[str]] = (0, [])

    def __retrace_path(
        self, hub_relaxation: dict[str, tuple[int, int]],
        dest: Hub
    ) -> list[str]:
        path: list[str] = []
        hub: Hub = dest
        while hub_relaxation:
            path.insert(0, hub.name)
            actual_cost, _ = hub_relaxation.pop(hub.name)
            prev_hub: Hub | None = None
            for prev, _ in hub.neighbor:
                if prev.name not in hub_relaxation:
                    continue
                if actual_cost - hub.move_cost == hub_relaxation[prev.name][0]:
                    prev_hub = prev
            if not prev_hub:
                break
            hub = prev_hub
        return path

    def __get_tracks(
        self, *, origin: Hub, dest: Hub,
        relax_cost: int, turn: int, link_capacity: int
    ) -> tuple[Any, ...]:
        next_turn = relax_cost
        if next_turn == maxsize:
            next_turn = 0
        hub_track = dest.hub_track.get(turn + next_turn)
        link_track: int | None = None
        if not hub_track:
            dest.hub_track[turn + next_turn] = 1
        else:
            dest.hub_track[turn + next_turn] += 1
        hub_track = dest.hub_track[turn + next_turn]
        if dest.metadata.zone == ZoneType.RESTRICTED:
            link = origin.link_track.get((dest.name, link_capacity))
            if not link:
                origin.link_track[(dest.name, link_capacity)] = {}
            link_track = origin.link_track[(dest.name, link_capacity)].get(
                turn + next_turn
            )
            if not link_track:
                origin.link_track[
                    (dest.name, link_capacity)
                ][turn + next_turn] = 1
            else:
                origin.link_track[
                    (dest.name, link_capacity)
                ][turn + next_turn] += 1
            link_track = origin.link_track[
                (dest.name, link_capacity)
            ][turn + next_turn]
        return hub_track, link_track

    def __set_to_original_tracks(
        self, *, hubs: dict[str, Hub], original_tracks: dict[str, Any]
    ) -> None:
        for name, hub in hubs.items():
            hub_track, link_track = original_tracks[name]
            hub.hub_track = hub_track
            hub.link_track = link_track

    def __dijkstra(
        self, *, hubs: dict[str, Hub], origin: Hub, dest: Hub, turn: int = 0
    ) -> None:
        minsize = -maxsize
        hub_relaxation = {hub_name: (maxsize, minsize) for hub_name in hubs}
        hub_relaxation[origin.name] = (0, int(origin.priority))
        hub_to_visit = [(0, int(origin.priority), origin)]
        original_hub_tracks = {
            name: (hub.hub_track.copy(), hub.link_track.copy())
            for name, hub in hubs.items()
        }
        if not origin.neighbor:
            raise ValueError(
                f"start_hub '{origin.name}' has no forward link"
            )
        while hub_to_visit:
            start_cost, start_priority, start = heapq.heappop(hub_to_visit)
            if start == dest:
                break
            if (
                (start_cost, -start_priority) !=
                (hub_relaxation[start.name][0], -hub_relaxation[start.name][1])
            ):
                continue
            for nghbr, capacity in start.neighbor:
                nghbr_cost, nghbr_priority = hub_relaxation[nghbr.name]
                if not nghbr.move_cost or nghbr == origin:
                    continue
                relax_cost = start_cost + nghbr.move_cost
                relax_priority = start_priority + int(nghbr.priority)
                if (
                    (relax_cost, -relax_priority) <
                    (nghbr_cost, -nghbr_priority)
                ):
                    hub_track, link_track = self.__get_tracks(
                        origin=start, dest=nghbr, relax_cost=relax_cost,
                        turn=turn, link_capacity=capacity
                    )
                    if (
                        (hub_track and hub_track > nghbr.metadata.max_drones)
                        or link_track and (link_track > capacity)
                    ):
                        continue
                    hub_relaxation[nghbr.name] = (relax_cost, relax_priority)
                    heapq.heappush(
                        hub_to_visit, (relax_cost, relax_priority, nghbr)
                    )
        dest_cost, _ = hub_relaxation[dest.name]
        if dest_cost == maxsize:
            return
        path = self.__retrace_path(hub_relaxation, dest)
        self.__set_to_original_tracks(
            hubs=hubs, original_tracks=original_hub_tracks
        )
        self.__path = (dest_cost, path)

    def get_path(self, *, origin: Hub, turn: int = 0) -> tuple[int, list[str]]:
        """Return the paths found."""
        self.__dijkstra(
            hubs=self.__hubs, origin=origin,
            dest=self.__dest, turn=turn
        )
        return self.__path
