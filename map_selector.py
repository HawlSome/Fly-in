# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   map_selector.py                                      :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/07 17:53:00 by varandri            #+#    #+#            #
#   Updated: 2026/11/07 22:11:31 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module containing all that is concerning a map selector."""
from pathlib import Path
from os.path import isdir
from InquirerPy import inquirer, get_style
import pyfiglet
from rich.console import Console
from rich.text import Text


class MapSelector:
    """A class that represents a map collector."""

    def __init__(self) -> None:
        """Initialize an instance of the actual class."""
        root_map = Path("./maps")
        self.__console = Console()
        self.__map_levels = [
            mp for mp in root_map.iterdir()
            if isdir(mp)
        ]
        self.__maps = {
            str(lvl).split("/")[-1]: [
                mp for mp in lvl.glob('*')
            ]
            for lvl in self.__map_levels
        }
        self.__print_logo()

    def __clear_terminal(self) -> None:
        self.__console.clear()

    def __print_logo(self) -> None:
        self.__clear_terminal()
        logo = pyfiglet.figlet_format("FLY-IN", font="ansi_shadow")
        self.__console.print(
            Text(logo),
            justify="center"
        )

    def select_map(self) -> Path:
        """Select a map in the terminal."""
        style = get_style({
            "answer": "#00E0A4", "pointer": "#00E0A4"
        })
        selected = False
        while not selected:
            level_choice = inquirer.select(
                message="Select a level",
                qmark="=>",
                amark="=>",
                choices=list(self.__maps.keys()) + ["exit"],
                default="easy",
                style=style
            ).execute()
            if level_choice == "exit":
                exit()
            map_choices = {
                str(mp.name).split('.')[0]: mp
                for mp in self.__maps[level_choice]
            }
            map_select = inquirer.select(
                message=f"Select a {level_choice} map",
                qmark="=>",
                amark="=>",
                choices=list(map_choices.keys()) + ["back", "exit"],
                style=style
            ).execute()
            if map_select == "back":
                self.__print_logo()
                continue
            if map_select == "exit":
                exit()
            selected = True

        print("\n")
        self.__console.print("—" * 50, justify="center")
        return map_choices[map_select]
