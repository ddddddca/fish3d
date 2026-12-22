# -*- coding: utf-8 -*-
"""自定义素材之一：贴图。一张图片铺到形状表面上。

    wood = fish3d.Texture("木头.png")
    box = fish3d.Cube(1.0, texture=wood)
"""

import os
import weakref

import pygame
from OpenGL.GL import *

_ALL_TEXTURES = weakref.WeakSet()


def reset_textures():
    """换新窗口时调用：旧窗口里的贴图已经不能用了，要重新上传。"""
    for tex in list(_ALL_TEXTURES):
        tex._tex = None


class Texture(object):
    """一张贴图。给图片路径就行，png、jpg、bmp 都支持。

    repeat=True  平铺，地面这种要重复的用 True
    smooth=False 让像素方块化（做像素风游戏时用）
    """

    def __init__(self, path, repeat=True, smooth=True):
        self.path = path
        self.repeat = bool(repeat)
        self.smooth = bool(smooth)
        self._tex = None
        self._size = None
        _ALL_TEXTURES.add(self)

    # ---------------- 内部

    def _load(self):
        if not os.path.exists(self.path):
            raise FileNotFoundError("找不到贴图文件：%s" % self.path)

        surface = pygame.image.load(self.path)
        if surface.get_alpha() is not None:
            surface = surface.convert_alpha()
        else:
            surface = surface.convert()
        width, height = surface.get_size()
        data = pygame.image.tostring(surface, "RGBA", True)

        tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex)
        wrap = GL_REPEAT if self.repeat else GL_CLAMP_TO_EDGE
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, wrap)
        filt = GL_LINEAR if self.smooth else GL_NEAREST
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, filt)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, filt)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, data)

        self._tex = tex
        self._size = (width, height)
        return tex

    def bind(self):
        tex = self._tex
        if tex is None:
            tex = self._load()
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex)

    @property
    def size(self):
        if self._size is None:
            self._load()
        return self._size

    def __repr__(self):
        return "Texture(%r)" % self.path
