#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   errors.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/04 16:48:28 by varandri            #+#    #+#            #
#   Updated: 2026/11/27 06:43:53 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A file containing all the Error types used in this program."""


class LineError(Exception):
    """Class that represents an Error of map line."""

    def __init__(self, message: str = "Syntax Error found.") -> None:
        """Create an instance of a LineError."""
        self.message = message
        super().__init__(self.message)


class MapDirNotFoundError(Exception):
    """Class that represents an Error of non exising map directory."""

    def __init__(self, message: str = "No existing Map Directory.") -> None:
        """Create an instance of a MapDirNotFoundError."""
        self.message = message
        super().__init__(self.message)


class LevelNotFoundError(Exception):
    """Class that represents an Error of non exising Level."""

    def __init__(self, message: str = "No level has been found") -> None:
        """Create an instance of a LevelNotFoundError."""
        self.message = message
        super().__init__(self.message)


class MapNotFoundError(Exception):
    """Class that represents an Error of non exising Map."""

    def __init__(self, message: str = "No map has been found") -> None:
        """Create an instance of a MapNotFoundError."""
        self.message = message
        super().__init__(self.message)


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
