#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   classes.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:33:01 by varandri            #+#    #+#            #
#   Updated: 2026/10/18 20:47:48 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every classes used in the project."""
from enums import ZoneType, DroneState, HubType
from pydantic import (
    BaseModel, Field, model_validator, ConfigDict, field_serializer
)


class HubMetadata(BaseModel):
    """A class representing the MetaData of an Hub."""

    zone: ZoneType = Field(default=ZoneType.NORMAL)
    color: str | None = Field(default=None)
    max_drones: int = Field(default=1)
    model_config = ConfigDict(extra="forbid")


class ConnectionMetadata(BaseModel):
    """A class representing the MetaData of a Hub Connection."""

    max_link_capacity: int = Field(default=1)
    model_config = ConfigDict(extra="forbid")


class Hub(BaseModel):
    """A class representing an Hub."""

    name: str = Field(min_length=1)
    type: HubType = Field(...)
    x: int = Field(...)
    y: int = Field(...)
    metadata: HubMetadata = Field(...)
    move_cost: int = Field(default=0)
    is_start: bool = Field(default=False)
    is_end: bool = Field(default=False)
    prev_hub: list[tuple["Hub", int]] = Field(default=[])
    next_hub: list[tuple["Hub", int]] = Field(default=[])

    @model_validator(mode="after")
    def move_cost_setter(self) -> "Hub":
        """Initialize the move cost of the current Hub."""
        metadata = self.metadata
        zone = metadata.zone
        if zone == ZoneType.NORMAL:
            self.move_cost = 1
        if zone == ZoneType.RESTRICTED:
            self.move_cost = 2
        if zone == ZoneType.PRIORITY:
            self.move_cost = 1
        return self

    @property
    def is_priority(self) -> bool:
        """A function that returns if the Hub is prior."""
        return self.metadata.zone == ZoneType.PRIORITY

    @property
    def get_coordinate(self) -> tuple[int, ...]:
        """A function that returns the coordinate of the actual hub."""
        return (self.x, self.y)

    @field_serializer("next_hub", "prev_hub")
    def serialize_connections(
        self,
        connections: list[tuple["Hub", int]],
    ) -> list[dict[str, str | int]]:
        """A serializer for the model_dump()"""
        return [
            {
                "hub": hub.name,
                "link_capacity": capacity,
            }
            for hub, capacity in connections
        ]


class Drone(BaseModel):
    """A class representing the MetaData of an Hub."""

    id: int = Field(...)
    state: DroneState = Field(default=DroneState.STOP)
