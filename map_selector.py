#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   map_selector.py                                      :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/07 17:53:00 by varandri            #+#    #+#            #
#   Updated: 2026/11/25 15:54:30 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module containing all that is concerning a map selector."""
from typing import Any
from pathlib import Path
from os.path import isdir
from InquirerPy import inquirer, get_style
import pyfiglet
from rich.console import Console
from rich.text import Text
from pydantic import BaseModel, ConfigDict, PrivateAttr
from errors import MapDirNotFoundError, LevelNotFoundError, MapNotFoundError
import sys


class MapSelector(BaseModel):
    """A class that represents a map collector."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    __console: Console = PrivateAttr(default_factory=Console)
    __map_levels: list[Path] = PrivateAttr(default_factory=list)
    __maps: dict[str, list[Path]] = PrivateAttr(default_factory=dict)

    def model_post_init(self, _: Any) -> None:
        """Initialize necessary attribute values of this model."""
        root_map = Path('./maps')
        try:
            for mp in root_map.iterdir():
                if isdir(mp):
                    self.__map_levels.append(mp)
            if not self.__map_levels:
                raise LevelNotFoundError(
                    "No level has been found inside 'maps/'"
                )
        except (FileNotFoundError, NotADirectoryError):
            raise MapDirNotFoundError
        try:
            for lvl in self.__map_levels:
                self.__maps[str(lvl).split("/")[-1]] = [
                    mp for mp in lvl.glob('*')
                ]
                if not self.__maps[str(lvl).split("/")[-1]]:
                    raise MapNotFoundError(
                        f"The level '{str(lvl).split('/')[-1]}' "
                        "has no maps inside it or cant be opened."
                    )
        except MapNotFoundError as e:
            raise MapNotFoundError(str(e))
        self.__print_logo()

    def __clear_terminal(self) -> None:
        """Clear all content currently displayed in the terminal."""
        self.__console.clear()

    def __print_logo(self) -> None:
        """Clear the terminal and display the application logo."""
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
                sys.exit()
            map_choices = {
                str(mp.name).rsplit('.', 1)[0]: mp
                for mp in self.__maps[level_choice]
            }
            map_select = inquirer.select(
                message="Select a map",
                qmark="=>",
                amark="=>",
                choices=list(map_choices.keys()) + ["back", "exit"],
                style=style
            ).execute()
            if map_select == "back":
                self.__print_logo()
                continue
            if map_select == "exit":
                sys.exit()
            selected = True
        print()
        self.__console.print("—" * 50, justify="center")
        return map_choices[map_select]
