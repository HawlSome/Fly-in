#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   errors.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/04 16:48:28 by varandri            #+#    #+#            #
#   Updated: 2026/11/05 14:34:44 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A file containing all the Error types used in this program."""


class CapacityError(Exception):
    """Class that represents an Error of capacity of a hub or a link."""

    def __init__(self, message: str = "Capacity error happened") -> None:
        """Create an instance of a CapacityError."""
        self.message = message
        super().__init__(self.message)


class PathError(Exception):
    """Class that represents an Error of Path of a pathfinder."""

    def __init__(self, message: str = "Capacity error happened") -> None:
        """Create an instance of a PathError."""
        self.message = message
        super().__init__(self.message)
