#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/10/17 23:59:17 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from parser import MapJson


def main():
    try:
        map = MapJson()
        print("MAP - Transformed into a Json in: 'map.json'")
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )


if __name__ == "__main__":
    main()
