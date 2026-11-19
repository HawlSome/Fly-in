# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   visual.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 16:54:22 by varandri            #+#    #+#            #
#   Updated: 2026/11/19 08:23:12 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that represent all code used for the visualization."""

from screeninfo import get_monitors
from classes import Hub, Drone
from typing import Any
import pyray as pr
import raylib as rl
from helper import Helper
from PIL.ImageColor import getrgb


class Visualizer:
    """A class that represents the visualizer."""

    def __init__(
        self, *, hubs: dict[str, Hub], drones: list[Drone],
        turn_track: dict[int, Any]
    ) -> None:
        """Initialize the instance of the actual class."""
        self.__hubs = hubs
        self.__drones = drones
        self.__turn_track = turn_track
        self.__h = get_monitors()[0].height
        self.__w = get_monitors()[0].width

    def __init_camera(self, camera: pr.Camera2D) -> None:
        screen_w = self.__w
        screen_h = self.__h
        camera.offset = pr.Vector2(
            pr.get_render_width() / 2.0,
            pr.get_render_height() / 2.0
        )
        camera.target = pr.Vector2(screen_w / 2, screen_h / 2)
        camera.rotation = 0.0
        camera.zoom = 1.0

    def __draw_links(self) -> None:
        done: list[set[str]] = []
        for hub_name in self.__hubs:
            hub_x, hub_y = self.__hubs[hub_name].x, self.__hubs[hub_name].y
            for nghb_name in self.__hubs[hub_name].neighbor:
                if {hub_name, nghb_name} in done:
                    print
                    continue
                nghb_x, nghb_y = (
                    self.__hubs[nghb_name].x, self.__hubs[nghb_name].y
                )
                pr.draw_line_ex(
                    pr.Vector2(hub_x, hub_y),
                    pr.Vector2(nghb_x, nghb_y),
                    2.0, pr.DARKGRAY
                )
                done.append({hub_name, nghb_name})
        done.clear()

    def __draw_hubs(self) -> None:
        for hub in self.__hubs.values():
            size = 30
            x, y = hub.coordinate
            # pr.draw_poly_lines_ex(pr.Vector2(x, y),
            # 6, size + 2, 0, 10.0, pr.DARKGRAY)
            # pr.draw_poly(pr.Vector2(x, y), 6, size, 0, (hub.color) + (255, ))
            pr.draw_circle(x, y, size, Helper.get_color(hub.color))
            pr.draw_circle_lines_ex(
                pr.Vector2(x, y), size + 2, 2.0, pr.DARKBROWN
            )

    def __draw_drones(self) -> None:
        start_coordinate = Helper.get_start_hub(self.__hubs).coordinate
        for _ in self.__drones:
            pr.draw_poly_lines_ex(
                start_coordinate, 4,
                15, 1, 2.0, Helper.get_color(getrgb("purple"))
            )

    def __visual_life_cycle(self) -> None:
        pr.set_target_fps(120)
        pr.set_exit_key(rl.KEY_NULL)
        camera = pr.Camera2D()
        self.__init_camera(camera)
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
            pr.clear_background(pr.WHITE)

            pr.begin_mode_2d(camera)

            if pr.is_key_released(rl.KEY_ESCAPE):
                pr.end_mode_2d()
                pr.end_drawing()
                break

            self.__draw_links()
            self.__draw_hubs()
            self.__draw_drones()

            pr.end_mode_2d()
            pr.end_drawing()

    def visualize(self) -> None:
        """Visualize the simulation of the program."""
        pr.set_trace_log_level(rl.LOG_NONE)
        pr.set_config_flags(rl.FLAG_MSAA_4X_HINT)
        pr.init_window(self.__w, self.__h, "Fly-in")
        self.__visual_life_cycle()
        pr.close_window()
