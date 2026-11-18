# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   visual.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 16:54:22 by varandri            #+#    #+#            #
#   Updated: 2026/11/18 17:31:09 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that represent all code used for the visualization."""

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

        camera = pr.Camera2D()
        camera.offset = pr.Vector2(
            pr.get_render_width() / 2.0,
            pr.get_render_height() / 2.0
        )
        camera.target = pr.Vector2(0.0, 0.0)
        camera.rotation = 0.0
        camera.zoom = 1.0

        while not pr.window_should_close():
            # Zoom with mouse wheel
            wheel = pr.get_mouse_wheel_move()

            if wheel != 0:
                # mouse = pr.get_mouse_position()

                # World position under mouse before zoom
                # mouse_world = pr.get_screen_to_world_2d(
                #     mouse, camera
                # )

                camera.zoom *= 1.0 + wheel * 0.1
                camera.zoom = max(0.1, min(camera.zoom, 10.0))

                # Keep the mouse position fixed in world space
                # mouse_world_after = pr.get_screen_to_world_2d(
                #     mouse, camera
                # )

                # camera.target.x += mouse_world.x - mouse_world_after.x
                # camera.target.y += mouse_world.y - mouse_world_after.y

            pr.begin_drawing()
            pr.clear_background(pr.RAYWHITE)

            pr.begin_mode_2d(camera)

            if pr.is_key_released(rl.KEY_ESCAPE):
                pr.end_mode_2d()
                pr.end_drawing()
                break

            pr.draw_text(
                "Scroll to zoom | ESC to quit",
                20, 20, 30, pr.BLACK
            )

            pr.end_mode_2d()
            pr.end_drawing()

    def visualize(self) -> None:
        """Visualize the simulation of the program."""
        pr.set_trace_log_level(rl.LOG_NONE)
        pr.init_window(self.__w, self.__h, "Fly-in")
        self.__visual_life_cycle()
        pr.close_window()
