# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   visual.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 16:54:22 by varandri            #+#    #+#            #
#   Updated: 2026/11/07 17:49:05 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module for the visualization of the program."""
from screeninfo import get_monitors
import pyray as pr
import raylib as rl


class Visualizer:
    """A class that represents the visualizer."""

    def __init__(self) -> None:
        """Initialize the instance of the actual class."""
        self.__h: int = get_monitors()[0].height
        self.__w: int = get_monitors()[0].width

    def __visual_life_cycle(self) -> None:
        pr.set_target_fps(120)
        pr.set_exit_key(rl.KEY_NULL)
        while not pr.window_should_close():
            pr.begin_drawing()

            pr.clear_background(pr.RAYWHITE)

            pr.draw_text(
                "Press ESC to quit",
                20,
                20,
                30,
                pr.BLACK
            )

            if pr.is_key_released(rl.KEY_ESCAPE):
                break

            pr.end_drawing()

    def visualize(self) -> None:
        """Visualize the simulation of the program."""
        pr.set_trace_log_level(rl.LOG_NONE)
        pr.init_window(self.__w, self.__h, "Fly-in")
        self.__visual_life_cycle()
        pr.close_window()
