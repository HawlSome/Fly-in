#!/usr/bin/env python3
# ########################################################################### #
#                                                                             #
#                                                          :::      ::::::::  #
#   visual.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42.fr>            +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/10/22 16:54:22 by varandri            #+#    #+#            #
#   Updated: 2026/11/26 18:30:12 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""A module that represent all code used for the visualization."""

from typing import Any

import pyray as pr
import raylib as rl
from PIL.ImageColor import getrgb
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr
from screeninfo import get_monitors

from classes import Drone, Hub
from helper import Helper


class AnimationState(BaseModel):
    """A class for saving the animation state."""

    turn: int = 1
    paused: bool = True
    run_one_turn: bool = False
    occupying_hub: dict[int, str] = Field(default_factory=dict)
    actual_coordinate: dict[int, tuple[float, float]] = Field(
        default_factory=dict
    )
    frames_left: dict[int, int] = Field(default_factory=dict)

    @classmethod
    def from_simulation(
        cls, hubs: dict[str, Hub], drones: list[Drone]
    ) -> "AnimationState":
        """Build the initial state with every drone on the start hub."""
        state = cls()
        start_hub = Helper.get_start_hub(hubs)
        x, y = start_hub.coordinate
        for drone in drones:
            state.occupying_hub[drone.id] = start_hub.name
            state.actual_coordinate[drone.id] = (float(x), float(y))
        return state


class Visualizer(BaseModel):
    """A class that represents the visualizer."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    hubs: dict[str, Hub]
    drones: list[Drone]
    turn_track: dict[int, Any]

    __w: int = PrivateAttr(default=0)
    __h: int = PrivateAttr(default=0)
    __state: AnimationState = PrivateAttr(default_factory=AnimationState)

    def model_post_init(self, ___: Any) -> None:
        """Initialize necessary attribute values of this model."""
        monitor = get_monitors()[0]
        self.__w = monitor.width
        self.__h = monitor.height
        self.__state = AnimationState.from_simulation(self.hubs, self.drones)

    def __init_camera(self, camera: pr.Camera2D) -> None:
        """Initialize the 2D camera position, rotation, and zoom."""
        camera.offset = pr.Vector2(
            pr.get_render_width() / 2.0,
            pr.get_render_height() / 2.0
        )
        camera.target = pr.Vector2(self.__w / 2, self.__h / 2)
        camera.rotation = 0.0
        camera.zoom = 1.0

    def __camera_move(self, camera: pr.Camera2D) -> None:
        """Move the camera according to the arrow-key controls."""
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
        """Zoom the camera in or out using the Control and plus/minus keys."""
        if not pr.is_key_down(rl.KEY_LEFT_CONTROL):
            return
        if pr.is_key_pressed(rl.KEY_EQUAL):
            camera.zoom *= 1.1
        if pr.is_key_pressed(rl.KEY_MINUS):
            camera.zoom *= 0.9
        camera.zoom = max(0.1, min(camera.zoom, 10.0))

    def __draw_links(self) -> None:
        """Draw each unique connection between two hubs."""
        done: set[frozenset[str]] = set()
        for hub_name, hub in self.hubs.items():
            for nghb_name in hub.neighbor:
                link = frozenset((hub_name, nghb_name))
                if link in done:
                    continue
                nghb = self.hubs[nghb_name]
                pr.draw_line_ex(
                    pr.Vector2(hub.x, hub.y),
                    pr.Vector2(nghb.x, nghb.y),
                    3.0, pr.DARKGRAY
                )
                done.add(link)

    def __draw_hubs(self, font: pr.Font) -> None:
        """Draw hubs and their names on the visualization."""
        size = 35
        for hub in self.hubs.values():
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
        """Draw each drone at its current animated position."""
        black = Helper.get_color(getrgb("black"))
        for drone in self.drones:
            x, y = self.__state.actual_coordinate[drone.id]
            margin = 11 if drone.id > 9 else 8
            pr.draw_circle(int(x), int(y), 18, black)
            pr.draw_text_ex(
                font, f"D{drone.id}", pr.Vector2(x - margin, y - 8),
                16, 1, pr.WHITE
            )

    def __draw_user_tip(self, font: pr.Font) -> None:
        """Draw the keyboard-control instructions panel."""
        black = Helper.get_color(getrgb("black"))
        lines = [
            "CTRL + '+'|'-': ZOOM",
            "ARROWS BUTTON: MOVE THE CAMERA",
            "R: RESET THE CAMERA POSITION",
            "SPACE: PAUSE / RESUME THE SIMULATION",
            "N: PLAY THE NEXT TURN",
            "CTRL + R: RESET THE SIMULATION",
            "ESC: EXIT",
        ]
        rectangle = pr.Rectangle(5, 5, 340, 220)
        pr.draw_rectangle(5, 5, 340, 220, pr.WHITE)
        for i, text in enumerate(lines):
            pr.draw_text_ex(
                font, text, pr.Vector2(14, 14 + 30 * i), 18, 1, black
            )
        pr.draw_rectangle_lines_ex(rectangle, 3.0, black)

    def __draw_turn(self, font: pr.Font, max_turn: int) -> None:
        """Draw the current and final turn counters."""
        black = Helper.get_color(getrgb("black"))
        turn = self.__state.turn - 1
        text = f"TURN : {turn} / {max_turn}"
        pr.draw_text_ex(
            font, text, pr.Vector2(14, 234), 18, 1, black
        )

    def __goal(self, target: str) -> tuple[float, float]:
        """Return the screen position of a hub or of a connection middle."""
        if "-" in target:
            a, b = target.split("-")
            mid_x, mid_y = Helper.get_middle_point(
                self.hubs[a], self.hubs[b]
            )
            return float(mid_x), float(mid_y)
        x, y = self.hubs[target].coordinate
        return float(x), float(y)

    def __step_drone(self, drone_id: int, target: str) -> bool:
        """Advance a drone one frame toward target; True once arrived."""
        state = self.__state
        if state.occupying_hub[drone_id] == target:
            return True
        left = state.frames_left.get(drone_id, 168)
        x, y = state.actual_coordinate[drone_id]
        goal_x, goal_y = self.__goal(target)
        state.actual_coordinate[drone_id] = (
            x + (goal_x - x) / left,
            y + (goal_y - y) / left,
        )
        left -= 1
        if left <= 0:
            state.actual_coordinate[drone_id] = (goal_x, goal_y)
            state.occupying_hub[drone_id] = target
            state.frames_left.pop(drone_id, None)
            return True
        state.frames_left[drone_id] = left
        return False

    def __animate_simulation(self, font: pr.Font) -> None:
        """Advance or pause the drone animation according to turn controls."""
        state = self.__state
        last_turn = max(self.turn_track.keys())

        if pr.is_key_released(rl.KEY_SPACE):
            state.paused = not state.paused
        if pr.is_key_released(rl.KEY_N):
            state.paused = True
            state.run_one_turn = True

        if (not state.paused or state.run_one_turn) and (
            state.turn in self.turn_track
        ):
            all_done = True
            for hub, drone_ids in self.turn_track[state.turn].items():
                for drone_id in drone_ids:
                    if not self.__step_drone(drone_id, hub):
                        all_done = False
            if all_done:
                state.run_one_turn = False
                if state.turn <= last_turn:
                    state.turn += 1
                else:
                    state.paused = True
        self.__draw_drones(font)

    def __visual_life_cycle(self) -> None:
        """Run the visualization window and handle each render-frame update."""
        font = pr.load_font("opsb.ttf")
        pr.set_target_fps(120)
        pr.set_exit_key(rl.KEY_NULL)
        camera = pr.Camera2D()
        self.__init_camera(camera)
        max_turn = max(self.turn_track.keys())
        while not pr.window_should_close():
            if pr.is_key_released(rl.KEY_ESCAPE):
                break
            self.__camera_move(camera)
            self.__camera_zoom(camera)
            if (
                not pr.is_key_down(rl.KEY_LEFT_CONTROL)
                and pr.is_key_released(rl.KEY_R)
            ):
                camera.offset = pr.Vector2(
                    pr.get_render_width() / 2.0,
                    pr.get_render_height() / 2.0
                )
                camera.target = pr.Vector2(self.__w / 2, self.__h / 2)
            if (
                pr.is_key_down(rl.KEY_LEFT_CONTROL)
                and pr.is_key_released(rl.KEY_R)
            ):
                self.__state = AnimationState.from_simulation(
                    self.hubs, self.drones
                )

            pr.begin_drawing()
            pr.clear_background(pr.WHITE)
            pr.begin_mode_2d(camera)
            self.__draw_links()
            self.__draw_hubs(font)
            self.__animate_simulation(font)
            pr.end_mode_2d()
            self.__draw_user_tip(font)
            self.__draw_turn(font, max_turn)
            pr.end_drawing()
        pr.unload_font(font)

    def visualize(self) -> None:
        """Visualize the simulation of the program."""
        pr.set_trace_log_level(rl.LOG_NONE)
        pr.set_config_flags(rl.FLAG_MSAA_4X_HINT)
        pr.init_window(self.__w, self.__h, "Fly-in")
        self.__visual_life_cycle()
        pr.close_window()
