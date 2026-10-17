#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   enums.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:28:29 by varandri            #+#    #+#            #
#   Updated: 2026/10/17 23:58:23 by varandri           ###   ########.fr      #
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

    STOP = "WAIT"
    MOVE = "move"
    ARRIVED = "arrived"
