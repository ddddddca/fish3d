# -*- coding: utf-8 -*-
"""把文字画到 3D 画面最上层（用 pygame 的字体渲染成贴图，再铺上去）。"""

import os

import pygame
from OpenGL.GL import *

_FONT_FILES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

_fonts = {}
_textures = {}


def _get_font(size):
    font = _fonts.get(size)
    if font is not None:
        return font
    font = None
    for path in _FONT_FILES:
        if os.path.exists(path):
            try:
                font = pygame.font.Font(path, size)
                break
            except Exception:
                font = None
    if font is None:
        font = pygame.font.SysFont("microsoftyahei,simhei,arial", size)
    _fonts[size] = font
    return font


def _get_texture(message, size, color):
    key = (message, size, tuple(color))
    cached = _textures.get(key)
    if cached is not None:
        return cached

    surface = _get_font(size).render(message, True, tuple(color))
    width, height = surface.get_size()
    data = pygame.image.tostring(surface, "RGBA", True)

    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, data)

    if len(_textures) > 200:                 # 太多就清理一次，别让显存越吃越多
        for old_tex, _, _ in _textures.values():
            glDeleteTextures(int(old_tex))
        _textures.clear()

    cached = (tex, width, height)
    _textures[key] = cached
    return cached


def draw(window, items):
    """items 是 [(文字, x, y, 字号, 颜色), ...]，像素坐标，左上角为原点。"""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, window.width, window.height, 0, -1, 1)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1.0, 1.0, 1.0, 1.0)

    for message, x, y, size, color in items:
        if not message:
            continue
        tex, width, height = _get_texture(message, size, color)
        glBindTexture(GL_TEXTURE_2D, tex)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 1)
        glVertex2f(x, y)
        glTexCoord2f(1, 1)
        glVertex2f(x + width, y)
        glTexCoord2f(1, 0)
        glVertex2f(x + width, y + height)
        glTexCoord2f(0, 0)
        glVertex2f(x, y + height)
        glEnd()

    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
