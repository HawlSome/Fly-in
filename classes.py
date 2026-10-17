#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   classes.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:33:01 by varandri            #+#    #+#            #
#   Updated: 2026/10/18 00:55:13 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every classes used in the project."""
from enums import ZoneType, DroneState
from pydantic import BaseModel, Field, model_validator, ConfigDict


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
    x: int = Field(...)
    y: int = Field(...)
    meta_data: HubMetadata = Field(...)
    move_cost: int = Field(default=0)
    is_start: bool = Field(default=False)
    is_end: bool = Field(default=False)
    next_hub: list[tuple["Hub", HubMetadata]] = Field(default=[])

    @model_validator(mode="after")
    def move_cost_setter(self) -> "Hub":
        """Initialize the move cost of the current Hub."""
        meta_data = self.meta_data
        zone_type = meta_data.zone_type
        if zone_type == ZoneType.NORMAL:
            self.move_cost = 1
        if zone_type == ZoneType.RESTRICTED:
            self.move_cost = 2
        if zone_type == ZoneType.PRIORITY:
            self.move_cost = 1
        return self

    @property
    def is_priority(self) -> bool:
        """A function that returns if the Hub is prior."""
        return self.meta_data.zone_type == ZoneType.PRIORITY

    @property
    def get_coordinate(self) -> tuple[int, ...]:
        """A function that returns the coordinate of the actual hub."""
        return (self.x, self.y)


class Drone(BaseModel):
    """A class representing the MetaData of an Hub."""

    id: int = Field(...)
    state: DroneState = Field(default=DroneState.STOP)
