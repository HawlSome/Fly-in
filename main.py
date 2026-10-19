#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/10/19 15:46:56 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from parser import MainParser


def main():
    try:
        drones, hubs = MainParser().parse()
        for drone in drones:
            print(drone.model_dump())
            print()
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )


if __name__ == "__main__":
    main()
