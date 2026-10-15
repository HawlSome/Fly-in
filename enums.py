# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   enums.py                                             :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/15 18:28:29 by varandri            #+#    #+#            #
#   Updated: 2026/10/15 20:08:20 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A Module containing every Enums used in the project."""
from enum import Enum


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
