#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/11/04 18:16:18 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""The main entry of the program."""
from parser import MainParser
from simulation import Simulator


def main() -> None:
    """Test function for the main program."""
    try:
        drones, hubs = MainParser().parse()
        simulator = Simulator(drones=drones, hubs=hubs)
        simulator.test()

        # print()
        # for hub in hubs.values():
        #     print(hub.name, hub.link_track, hub.hub_track)
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )


if __name__ == "__main__":
    main()
