#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   main.py                                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/02 07:10:46 by varandri            #+#    #+#            #
#   Updated: 2026/10/18 20:48:56 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from parser import MainParser


def main():
    try:
        nbd, hubs = MainParser()
        print(nbd)
        for hb in hubs:
            print(hb.model_dump())
            print()
    except ValueError as e:
        print(
            "[ERROR] - "
            f"{e.__class__.__name__}: "
            f"{e}"
        )


if __name__ == "__main__":
    main()
