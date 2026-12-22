# -*- coding: utf-8 -*-
"""fish3d —— 像 pygame 一样简单，但是 3D 的 Python 小游戏库。

最简例子：

    import fish3d

    win = fish3d.Window(900, 600, "我的 3D 世界")
    cam = fish3d.Camera(win)                    # WASD 走，右键拖动看
    ground = fish3d.Plane(24, 24)
    box = fish3d.Cube(1.0, fish3d.Colors["橙"])

    while win.running:
        win.begin()
        win.draw(ground)
        win.draw(box, position=(0, 0.5, 0), ry=win.time * 60)
        win.text("WASD 走动，按住鼠标右键拖动画视角", 12, 10)
        win.end()

装：pip install .      用：import fish3d
"""

import pygame

from .shapes import Shape, Cube, Plane, Sphere, Grid, Axis, Model
from .materials import Texture
from .sound import Sound
from .camera import Camera
from .window import Window

__version__ = "0.2.0"

__all__ = [
    "Window", "Camera", "Shape", "Cube", "Plane", "Sphere", "Grid", "Axis", "Model",
    "Texture", "Sound", "Colors", "init", "quit",
]

# 常用颜色，直接 fish3d.Colors["橙"] 就能用
Colors = {
    "白": (240, 240, 240),
    "黑": (30, 30, 34),
    "红": (226, 84, 72),
    "橙": (255, 148, 64),
    "黄": (240, 206, 92),
    "绿": (96, 190, 120),
    "青": (86, 196, 200),
    "蓝": (92, 140, 236),
    "紫": (160, 130, 226),
    "粉": (238, 140, 176),
    "灰": (140, 146, 160),
    "棕": (168, 122, 82),
    "草": (86, 150, 92),
    "土": (132, 104, 78),
    "水": (66, 132, 190),
}


def init():
    """提前初始化（一般不用写，Window 会自己初始化）。"""
    pygame.init()
    pygame.font.init()


def quit():
    """关掉游戏时调用一次。"""
    pygame.quit()
