# -*- coding: utf-8 -*-
"""第一人称相机：WASD 走路，Q/E 升降，按住鼠标右键拖动转视角。"""

import math

import pygame
from OpenGL.GLU import gluLookAt


def _clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


class Camera(object):
    """相机。yaw 是左右转头，pitch 是抬头低头（单位都是度）。"""

    def __init__(self, window, position=(0.0, 4.0, 10.0), yaw=0.0, pitch=-18.0,
                 speed=6.0, mouse_look=True, sensitivity=0.18):
        self.window = window
        self.position = [float(v) for v in position]
        self.yaw = float(yaw)
        self.pitch = float(pitch)
        self.speed = float(speed)
        self.mouse_look = mouse_look
        self.sensitivity = float(sensitivity)
        self._dragging = False
        window.camera = self

    # ---------------- 朝向

    @property
    def forward(self):
        p = math.radians(self.pitch)
        y = math.radians(self.yaw)
        return (math.cos(p) * math.sin(y), math.sin(p), -math.cos(p) * math.cos(y))

    def look_at(self, target):
        """把镜头转向某个点，比如 look_at((0, 1, 0)) 就看向原点上方。"""
        dx = target[0] - self.position[0]
        dy = target[1] - self.position[1]
        dz = target[2] - self.position[2]
        self.yaw = math.degrees(math.atan2(dx, -dz))
        self.pitch = _clamp(math.degrees(math.atan2(dy, math.hypot(dx, dz))), -89.0, 89.0)

    def move(self, dx=0.0, dy=0.0, dz=0.0):
        self.position[0] += dx
        self.position[1] += dy
        self.position[2] += dz

    # ---------------- 每帧更新

    def update(self, dt, window=None):
        win = window or self.window

        if self.mouse_look:
            for event in win.events_list:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                    self._dragging = True
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 3:
                    self._dragging = False
                elif event.type == pygame.MOUSEMOTION and self._dragging:
                    self.yaw += event.rel[0] * self.sensitivity
                    self.pitch = _clamp(self.pitch - event.rel[1] * self.sensitivity, -89.0, 89.0)

        if win.key("left"):
            self.yaw -= 90.0 * dt
        if win.key("right"):
            self.yaw += 90.0 * dt
        if win.key("up"):
            self.pitch = _clamp(self.pitch + 60.0 * dt, -89.0, 89.0)
        if win.key("down"):
            self.pitch = _clamp(self.pitch - 60.0 * dt, -89.0, 89.0)

        y = math.radians(self.yaw)
        fx, fz = math.sin(y), -math.cos(y)      # 正前方（水平方向）
        rx, rz = math.cos(y), math.sin(y)       # 右手边

        step = self.speed * dt
        if win.key("shift"):
            step *= 2.5
        if win.key("w"):
            self.position[0] += fx * step
            self.position[2] += fz * step
        if win.key("s"):
            self.position[0] -= fx * step
            self.position[2] -= fz * step
        if win.key("a"):
            self.position[0] -= rx * step
            self.position[2] -= rz * step
        if win.key("d"):
            self.position[0] += rx * step
            self.position[2] += rz * step
        if win.key("e"):
            self.position[1] += step
        if win.key("q"):
            self.position[1] -= step

    def apply(self):
        """把这个相机摆到当前的画面里（窗口每帧开头会自动调用）。"""
        f = self.forward
        px, py, pz = self.position
        gluLookAt(px, py, pz, px + f[0], py + f[1], pz + f[2], 0.0, 1.0, 0.0)
