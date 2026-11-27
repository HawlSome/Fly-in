#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/11/28 02:19:40 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""The main entry of the program."""
from parser import Parser
from simulation import Simulator
from helper import Helper
from visual import Visualizer
from errors import (
    MapDirNotFoundError, LevelNotFoundError, MapNotFoundError, PathError,
    LineError, EmptyFileError, MissingLineError
)
from pydantic import ValidationError

if __name__ == "__main__":
    try:
        drones, hubs = Parser().parse()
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
    except PathError as e:
        print(
            f"[ERROR] {e.__class__.__name__} - "
            f"{e}"
        )
    except (LineError, EmptyFileError, MissingLineError) as e:
        print(e)
    except ValidationError as ve:
        for error in ve.errors():
            print(
                f"[ERROR] - {error["type"]}: {error["msg"].split(", ", 1)[-1]}"
            )
            if "[ERROR line]" in error["msg"]:
                print(
                    "\nExpected formats:\n"
                    "  - nb_drones: value(int: 0 <= a <=1000)\n"
                    "  - hub_type(hub|start_hub|end_hub): hub_name(string)"
                    " x(int: -100<= number <= 100) y(int: -100<= number <="
                    " 100) [color=value(string) max_drone=value(int: 0 <= "
                    "a <= 1000) zone=value(restricted"
                    "|priority|normal|blocked)]\n"
                    "  - connection: hub_name(string)-hub_name(string) "
                    "[max_link_capacity=value(int: 0 <= a <= 1000)]"
                )
