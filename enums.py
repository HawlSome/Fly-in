#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   enums.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:28:29 by varandri            #+#    #+#            #
#   Updated: 2026/10/22 16:51:37 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every Enums used in the project."""
from enum import Enum


class HubType(Enum):
    """An Enum class that represents the type of an Hub."""

    START = "start_hub"
    END = "end_hub"
    HUB = "hub"


class ZoneType(Enum):
    """An Enum class that represents the type of the zone."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class DroneState(Enum):
    """An Enum class that represents the state of a drone."""

    STOP = "wait"
    MOVE = "move"
    ARRIVED = "arrived"


class HubStatus(Enum):
    """An Enum class that represents the status of an Hub."""

    OCCUPIED = "occupied"
    FREE = "free"
