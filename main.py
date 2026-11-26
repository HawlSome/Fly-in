#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/11/26 15:55:47 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""The main entry of the program."""
from parser import MainParser
from simulation import Simulator
from helper import Helper
from visual import Visualizer
from errors import MapDirNotFoundError, LevelNotFoundError, MapNotFoundError
from pydantic import ValidationError

if __name__ == "__main__":
    try:
        drones, hubs = MainParser().parse()
        simulator = Simulator(drones=drones, hubs=hubs)
        turn_track = simulator.track_drones_move()
        Helper.normalize_y_axis(hubs=hubs)
        Helper.scale_coordinate(hubs=hubs)
        visualizer = Visualizer(
            hubs=hubs, drones=drones, turn_track=turn_track
        )
        visualizer.visualize()
    except (KeyboardInterrupt, EOFError) as e:
        print(
            f"[ERROR] - {e.__class__.__name__}: "
            "The programm stopped unexpectedly"
        )
    except (
        MapDirNotFoundError, LevelNotFoundError,
        MapNotFoundError, IsADirectoryError
    ) as e:
        print(
            f"[Error] - {e.__class__.__name__}: {e}\n"
            "Make sure that the map respect this structure:\n"
            "maps/\n"
            "└── level_name/\n"
            "  └── maps_file\n"
            "└── level_name/\n"
            "...\n"
            "And make sure that each file/directory has the right persmission."
        )
    except PermissionError as e:
        name = str(e).split(":")[-1]
        print(
            f"[ERROR] - {e.__class__.__name__}: "
            f"{name} has no permission to be opened."
        )
    except ValidationError as ve:
        for error in ve.errors():
            print(
                f"[ERROR] - {error["type"]}: {error["msg"].split(", ", 1)[-1]}"
            )
