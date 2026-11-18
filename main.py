#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/11/18 17:27:33 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""The main entry of the program."""
from parser import MainParser
from simulation import Simulator
from helper import Helper


def main() -> None:
    """Test function for the main program."""
    try:
        drones, hubs = MainParser().parse()
        simulator = Simulator(drones=drones, hubs=hubs)
        simulator.run_simulation()
        Helper.scale_coordinate(hubs=hubs)
        # visualizer = Visualizer()
        # visualizer.visualize()

        # print()
        # for hub in hubs.values():
        #     print(hub.name, hub.x, hub.y)
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )
    except (KeyboardInterrupt, EOFError) as e:
        print(
            f"[ERROR] - {e.__class__.__name__}: "
            "The programm stopped unexpectedly"
        )


if __name__ == "__main__":
    main()
