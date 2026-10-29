#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/10/29 13:33:09 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""The main entry of the program."""
from enums import HubType
from classes import Hub
from parser import MainParser
from pathfinder import PathFinder


def main() -> None:
    """Test function for the main program."""
    try:
        drones, hubs = MainParser().parse()
        start: Hub
        end: Hub
        for hub in hubs.values():
            if hub.type == HubType.START:
                start = hub
            if hub.type == HubType.END:
                end = hub
        pathfinder = PathFinder(start, end, hubs)
        print(pathfinder.get_paths(), len(pathfinder.get_paths()))
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )


if __name__ == "__main__":
    main()
