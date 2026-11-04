#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   classes.py                                           :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:33:01 by varandri            #+#    #+#            #
#   Updated: 2026/11/04 17:44:14 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every classes used in the project."""
from enums import ZoneType, DroneState, HubType, HubStatus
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
    move_cost: int = Field(default=0)
    is_start: bool = Field(default=False)
    is_end: bool = Field(default=False)
    neighbor: dict[str, int] = Field(default={})
    metadata: HubMetadata = Field(...)
    drones: list["Drone"] = Field(default=[])
    status: HubStatus = Field(default=HubStatus.FREE)
    hub_track: dict[int, int] = Field(default={})
    link_track: dict[str, dict[int, int]] = Field(default={})

    @model_validator(mode="after")
    def move_cost_setter(self) -> "Hub":
        """Initialize the move cost of the current Hub."""
        metadata = self.metadata
        zone = metadata.zone
        self.move_cost = {
            ZoneType.BLOCKED: 0,
            ZoneType.NORMAL: 1,
            ZoneType.PRIORITY: 1,
            ZoneType.RESTRICTED: 2
        }[zone]
        return self

    @model_validator(mode="after")
    def validate_cost_type(self) -> "Hub":
        """Validate the the type of the zone with the type of the Hub."""
        if self.type == HubType.END and not self.move_cost:
            raise ValueError(
                f"End hub '{self.name}' can't be set as a 'BLOCKED' zone"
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

    @field_serializer("neighbor")
    def serialize_connections(
        self,
        connections: list[tuple["Hub", int]],
    ) -> list[dict[str, str | int]]:
        """Serialize the actual model for the model_dump() ."""
        return [
            {
                "hub": hub.name,
                "Link_capacity": capacity,
            }
            for hub, capacity in connections
        ]

    def store_drone(self, drone: "Drone") -> None:
        """Store a drone to the actual hub."""
        hub_type = self.type
        max_drones = self.metadata.max_drones
        if hub_type == HubType.HUB and len(self.drones) >= max_drones:
            self.status = HubStatus.OCCUPIED
            return
        self.drones.append(drone)

    def remove_drone(self, drone: "Drone") -> None:
        """Remove a drone to the actual hub."""
        if drone in self.drones:
            drone_idx = self.drones.index(drone)
            self.drones.pop(drone_idx)
        if self.status == HubStatus.OCCUPIED:
            self.status = HubStatus.FREE


class Drone(BaseModel):
    """A class representing the MetaData of an Hub."""

    id: int = Field(...)
    state: DroneState = Field(default=DroneState.STOP)
    actual_hub: Hub | None = Field(default=None)

    def move(self, *, origin: Hub, dest: Hub, turn: int) -> None:
        """Move the actual drone from origin hub to a destinated hub"""
        from errors import CapacityError
        turn_to_dest = turn + dest.move_cost
        link = origin.link_track.get(dest.name)
        dest_hub_track = dest.hub_track.get(turn_to_dest)
        if not link:
            origin.link_track[dest.name] = {}
        if not dest_hub_track:
            dest.hub_track[turn_to_dest] = 0
        for i in range(turn + 1, turn_to_dest + 1):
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
            origin.link_track[dest.name][i] += 1
        if dest.hub_track[turn_to_dest] + 1 > dest.metadata.max_drones:
            raise CapacityError(
                f"The hub '{dest.name}' has already max dones."
            )
        dest.hub_track[turn_to_dest] += 1

    def move_to_hub(self, *, origin: Hub | None, dest: Hub) -> None:
        """Move a drone from an origin hub to a destinated Hub."""
        if origin:
            origin.remove_drone(self)
        dest.store_drone(self)
        self.actual_hub = dest

    @field_serializer("actual_hub")
    def serialize_connections(self, actual_hub: Hub | None) -> str:
        """Serialize the actual model for the model_dump()."""
        if actual_hub:
            return actual_hub.name
        return ""
