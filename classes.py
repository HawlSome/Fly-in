#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   classes.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:33:01 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 02:13:32 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every classes used in the project."""
from typing import Any
from enums import ZoneType, HubType
from pydantic import BaseModel, Field, model_validator, ConfigDict
from PIL.ImageColor import getrgb


class HubMetadata(BaseModel):
    """A class representing the MetaData of an Hub."""

    zone: ZoneType = Field(default=ZoneType.NORMAL)
    color: str | None = Field(default=None)
    max_drones: int = Field(default=1, ge=0, le=1000)
    model_config = ConfigDict(extra="forbid")


class ConnectionMetadata(BaseModel):
    """A class representing the MetaData of a Hub Connection."""

    max_link_capacity: int = Field(default=1, gt=0, le=1000)
    model_config = ConfigDict(extra="forbid")


class Hub(BaseModel):
    """A class representing an Hub."""

    name: str = Field(min_length=1)
    type: HubType = Field(...)
    x: int = Field(le=100, ge=-100)
    y: int = Field(le=100, ge=-100)
    move_cost: int = Field(default=0)
    neighbor: dict[str, int] = Field(default={})
    metadata: HubMetadata = Field(...)
    hub_track: dict[int, int] = Field(default={})
    link_track: dict[str, dict[int, int]] = Field(default={})

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        metadata = self.metadata
        zone = metadata.zone
        self.move_cost = {
            ZoneType.BLOCKED: 0,
            ZoneType.NORMAL: 1,
            ZoneType.PRIORITY: 1,
            ZoneType.RESTRICTED: 2
        }[zone]

    @model_validator(mode="after")
    def validate_cost_type(self) -> "Hub":
        """Validate the the type of the zone with the type of the Hub."""
        if (
            (self.type == HubType.END and not self.move_cost) or
            (self.type == HubType.START and not self.move_cost)
        ):
            raise ValueError(
                f"The {self.type.value} '{self.name}' can't be set as"
                " a 'BLOCKED' zone"
            )
        return self

    def __lt__(self, other: "Hub") -> bool:
        """Decide which hub is greater for heapq."""
        if int(self.priority) < int(other.priority):
            return int(self.priority) < int(other.priority)
        else:
            return self.name < other.name

    @property
    def priority(self) -> bool:
        """A function that returns if the Hub is prior."""
        return self.metadata.zone == ZoneType.PRIORITY

    @property
    def coordinate(self) -> tuple[int, ...]:
        """A function that returns the coordinate of the actual hub."""
        return (self.x, self.y)

    @property
    def color(self) -> tuple[int, ...]:
        """Return the rgb color of the actual hub."""
        from time import time
        try:
            r, g, b, *_ = getrgb(self.metadata.color)
        except Exception:
            if (
                self.metadata.color and
                self.metadata.color.lower() in "rainbow"
            ):
                rainbow = ["red", "green", "cyan", "orange"]
                color = rainbow[int(time() / 0.3) % len(rainbow)]
                r, g, b, *_ = getrgb(color)
            else:
                r, g, b, *_ = getrgb("black")
        return r, g, b


class Drone(BaseModel):
    """A class representing the MetaData of an Hub."""

    id: int = Field(default=0)

    def move(
        self, *, origin: Hub, dest: Hub,
        turn: int, check_mode: bool = False
    ) -> None:
        """Move the actual drone from origin hub to a destinated hub."""
        from errors import CapacityError
        turn_to_dest = turn + dest.move_cost
        link = origin.link_track.get(dest.name)
        dest_hub_track = dest.hub_track.get(turn_to_dest)
        if not link:
            origin.link_track[dest.name] = {}
        if not dest_hub_track:
            dest.hub_track[turn_to_dest] = 0
        for i in range(turn, turn_to_dest):
            link_track = origin.link_track[dest.name].get(i)
            if not link_track:
                origin.link_track[dest.name][i] = 0
            if (
                origin.link_track[dest.name][i] + 1
                > origin.neighbor[dest.name]
            ):
                raise CapacityError(
                    f"The link from {origin.name}-{dest.name} is already full."
                )
            if not check_mode:
                origin.link_track[dest.name][i] += 1
        if (
            dest.type == HubType.HUB and
            dest.hub_track[turn_to_dest] + 1 > dest.metadata.max_drones
        ):
            raise CapacityError(
                f"The hub '{dest.name}' has already max dones."
            )
        if not check_mode:
            dest.hub_track[turn_to_dest] += 1
