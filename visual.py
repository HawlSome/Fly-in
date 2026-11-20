# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   visual.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 16:54:22 by varandri            #+#    #+#            #
#   Updated: 2026/11/20 20:23:39 by varandri           ###   ########.fr      #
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


class AnimationState:
    """A class for saving the animation state."""

    def __init__(self, hubs: dict[str, Hub], drones: list[Drone]) -> None:
        """Initialize the instance of this actual class."""
        self.turn = 0
        self.occupying_hub: dict[int, str] = {}
        start_hub = Helper.get_start_hub(hubs)
        for drone in drones:
            self.occupying_hub[drone.id] = start_hub.name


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
        self.__animation_state = AnimationState(hubs, drones)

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

    def __camera_move(self, camera: pr.Camera2D) -> None:
        camera_speed = 5
        if pr.is_key_down(rl.KEY_LEFT):
            camera.target.x -= camera_speed
        if pr.is_key_down(rl.KEY_UP):
            camera.target.y -= camera_speed
        if pr.is_key_down(rl.KEY_RIGHT):
            camera.target.x += camera_speed
        if pr.is_key_down(rl.KEY_DOWN):
            camera.target.y += camera_speed

    def __camera_zoom(self, camera: pr.Camera2D) -> None:
        if (
            pr.is_key_down(rl.KEY_LEFT_CONTROL) and
            pr.is_key_pressed(rl.KEY_EQUAL)
        ):
            camera.zoom *= 1.0 + 1 * 0.1
            camera.zoom = max(0.1, min(camera.zoom, 10.0))
        if (
            pr.is_key_down(rl.KEY_LEFT_CONTROL) and
            pr.is_key_pressed(rl.KEY_MINUS)
        ):
            camera.zoom *= 1.0 - 1 * 0.1
            camera.zoom = max(0.1, min(camera.zoom, 10.0))

    def __draw_links(self) -> None:
        done: list[set[str]] = []
        for hub_name in self.__hubs:
            hub_x, hub_y = self.__hubs[hub_name].coordinate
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
                    3.0, pr.DARKGRAY
                )
                done.append({hub_name, nghb_name})
        done.clear()

    def __draw_hubs(self, font: pr.Font) -> None:
        for hub in self.__hubs.values():
            size = 35
            x, y = hub.coordinate
            pr.draw_circle(x, y, size, pr.WHITE)
            pr.draw_circle_lines_ex(
                pr.Vector2(x, y), size + 2, 6.0, Helper.get_color(hub.color)
            )
            pr.draw_text_ex(
                font, hub.name, pr.Vector2(x - 17, y + 40),
                18, 1, pr.PURPLE
            )

    def __draw_drones(self, font: pr.Font) -> None:
        x, y = Helper.get_start_hub(self.__hubs).coordinate
        for drone in self.__drones:
            margin = 8
            if drone.id > 9:
                margin += 3
            pr.draw_circle(
                x, y, 18, Helper.get_color(getrgb("black"))
            )
            name_coordinate = pr.Vector2(x - margin, y - 8)
            pr.draw_text_ex(
                font, f"D{drone.id}", name_coordinate,
                16, 1, pr.WHITE
            )

    def __draw_drones_per_hub(
        self, hub: str, drone: Drone,
        font: pr.Font
    ) -> None:
        margin = 8
        if "-" not in hub:
            hb = self.__hubs[hub]
            x, y = hb.coordinate
        else:
            a, b = hub.split("-")
            huba_a, hub_b = self.__hubs[a], self.__hubs[b]
            mid_x, mid_y = Helper.get_middle_point(huba_a, hub_b)
            x, y = int(mid_x), int(mid_y)
        if drone.id > 9:
            margin += 3
        pr.draw_circle(
            x, y, 18, Helper.get_color(getrgb("black"))
        )
        name_coordinate = pr.Vector2(x - margin, y - 8)
        pr.draw_text_ex(
            font, f"D{drone.id}", name_coordinate,
            16, 1, pr.WHITE
        )

    def __draw_user_tip(self, font: pr.Font) -> None:
        rectangle = pr.Rectangle(5, 5, 300, 190)
        pr.draw_rectangle(5, 5, 300, 190, pr.WHITE)
        pr.draw_text_ex(
            font, "ESC: EXIT", pr.Vector2(14, 14),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_text_ex(
            font, "CTRL + '+'|'-': ZOOM", pr.Vector2(14, 14 + 30),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_text_ex(
            font, "ARROWS BUTTON: MOVE THE CAMERA",
            pr.Vector2(14, 14 + (30 * 2)),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_text_ex(
            font, "SPACE: PAUSE THE SIMULATION",
            pr.Vector2(14, 14 + (30 * 3)),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_text_ex(
            font, "N: PASS TO THE NEXT TURN",
            pr.Vector2(14, 14 + (30 * 4)),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_text_ex(
            font, "R: RESET THE CAMERA",
            pr.Vector2(14, 14 + (30 * 5)),
            18, 1, Helper.get_color(getrgb("black"))
        )
        pr.draw_rectangle_lines_ex(
            rectangle, 3.0, Helper.get_color(getrgb("black"))
        )

    def __animate_simulation(self, font: pr.Font) -> None:
        pause = True
        if pr.is_key_released(rl.KEY_SPACE):
            pause = not pause
        if pr.is_key_released(rl.KEY_N):
            pause = True
            if self.__animation_state.turn < max(self.__turn_track.keys()):
                self.__animation_state.turn += 1
            turn = self.__animation_state.turn
            for hub, drones in self.__turn_track[turn].items():
                for drone_id in drones:
                    drone = Helper.get_drone_by_id(self.__drones, drone_id)
                    self.__animation_state.occupying_hub[drone_id] = hub
        if not self.__animation_state.turn:
            self.__draw_drones(font)
        if not pause:
            self.__animation_state.turn += 1
        else:
            turn = self.__animation_state.turn
            for drone in self.__drones:
                hub = self.__animation_state.occupying_hub[drone.id]
                self.__draw_drones_per_hub(hub, drone, font)

    def __visual_life_cycle(self) -> None:
        font = pr.load_font("opsb.ttf")
        pr.set_target_fps(120)
        pr.set_exit_key(rl.KEY_NULL)
        camera = pr.Camera2D()
        self.__init_camera(camera)
        while not pr.window_should_close():
            self.__camera_move(camera)
            self.__camera_zoom(camera)
            if pr.is_key_released(rl.KEY_R):
                self.__init_camera(camera)

            pr.begin_drawing()
            pr.clear_background(pr.WHITE)
            pr.begin_mode_2d(camera)

            if pr.is_key_released(rl.KEY_ESCAPE):
                pr.end_mode_2d()
                pr.end_drawing()
                break

            self.__draw_links()
            self.__draw_hubs(font)
            self.__animate_simulation(font)

            pr.end_mode_2d()
            self.__draw_user_tip(font)
            pr.end_drawing()

    def visualize(self) -> None:
        """Visualize the simulation of the program."""
        pr.set_trace_log_level(rl.LOG_NONE)
        pr.set_config_flags(rl.FLAG_MSAA_4X_HINT)
        pr.init_window(self.__w, self.__h, "Fly-in")
        self.__visual_life_cycle()
        pr.close_window()
