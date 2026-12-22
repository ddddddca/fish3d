# -*- coding: utf-8 -*-
"""窗口：开一个带 OpenGL 的窗口，负责清屏、透视、收键盘鼠标、画形状和写字。

用法（和 pygame 差不多）：

    win = Window(900, 600, "我的 3D 世界")
    while win.running:
        win.begin()      # 清屏、设置镜头
        win.draw(cube)   # 画东西
        win.end()        # 显示到屏幕上
"""

import pygame
from OpenGL.GL import *
from OpenGL.GLU import gluPerspective

from . import text as _text
from . import shapes as _shapes
from . import materials as _materials

KEY_ALIAS = {
    "w": pygame.K_w, "a": pygame.K_a, "s": pygame.K_s, "d": pygame.K_d,
    "q": pygame.K_q, "e": pygame.K_e,
    "r": pygame.K_r, "f": pygame.K_f,
    "上": pygame.K_UP, "下": pygame.K_DOWN, "左": pygame.K_LEFT, "右": pygame.K_RIGHT,
    "up": pygame.K_UP, "down": pygame.K_DOWN, "left": pygame.K_LEFT, "right": pygame.K_RIGHT,
    "空格": pygame.K_SPACE, "space": pygame.K_SPACE,
    "回车": pygame.K_RETURN, "enter": pygame.K_RETURN,
    "shift": pygame.K_LSHIFT, "ctrl": pygame.K_LCTRL,
    "esc": pygame.K_ESCAPE,
}

DEFAULT_BACKGROUND = (26, 28, 38)


class Window(object):
    """3D 窗口。自己不用管 OpenGL 的初始化，建好就能画。"""

    def __init__(self, width=900, height=640, title="fish3d", background=DEFAULT_BACKGROUND,
                 fps=60, vsync=False):
        pygame.init()
        pygame.font.init()

        self.width = int(width)
        self.height = int(height)
        self.background = tuple(background)
        self.fps = int(fps)
        self.title = title
        self._flags = pygame.DOUBLEBUF | pygame.OPENGL | pygame.RESIZABLE

        self.screen = pygame.display.set_mode((self.width, self.height), self._flags,
                                              vsync=1 if vsync else 0)
        pygame.display.set_caption(title)

        self.clock = pygame.time.Clock()
        self.dt = 0.0                  # 上一帧花了多少秒
        self.time = 0.0                # 从开窗到现在过了多少秒
        self.running = True
        self.events_list = []
        self.camera = None
        self._texts = []

        self._init_gl()

        # 新窗口 = 新的显卡环境，之前编译过的形状、上传过的贴图都要重来
        _shapes.reset_lists()
        _materials.reset_textures()

    # ---------------- 初始化

    def _init_gl(self):
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glShadeModel(GL_SMOOTH)

        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.38, 0.38, 0.45, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.97, 0.90, 1.0))
        glLightfv(GL_LIGHT0, GL_SPECULAR, (0.25, 0.25, 0.25, 1.0))

        glEnable(GL_COLOR_MATERIAL)    # 让 glColor 直接决定物体颜色
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        glEnable(GL_NORMALIZE)

        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glEnable(GL_LINE_SMOOTH)

    # ---------------- 一帧的开始 / 结束

    def begin(self):
        """清屏、定透视、摆相机、收事件。每帧第一句就写它。"""
        self.dt = min(self.clock.tick(self.fps) / 1000.0, 0.06)
        self.time += self.dt

        self.events_list = pygame.event.get()
        for event in self.events_list:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self.width, self.height = event.w, event.h
                self.screen = pygame.display.set_mode((event.w, event.h), self._flags)

        glViewport(0, 0, max(1, self.width), max(1, self.height))
        r, g, b = self.background
        glClearColor(r / 255.0, g / 255.0, b / 255.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60.0, float(max(1, self.width)) / float(max(1, self.height)), 0.05, 900.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        if self.camera is not None:
            self.camera.update(self.dt, self)
            self.camera.apply()

        glDisable(GL_TEXTURE_2D)       # 默认不贴图，哪个形状要贴图自己打开

        # 灯光的方向放在相机之后设置，太阳才会固定在世界里
        glLightfv(GL_LIGHT0, GL_POSITION, (0.45, 1.0, 0.35, 0.0))

        self._texts = []

    def end(self):
        """把这一帧显示出来。每帧最后一句写它。"""
        pygame.display.flip()

    # ---------------- 画东西

    def draw(self, shape, position=None, rotation=None, scale=None, color=None,
             texture=None, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
        """把一个形状画到世界里。

        position / rotation 可以写成 (x, y, z) 元组，也可以分开写 x=.. y=.. z=..。
        scale 写一个数字是整体放大，写 (sx, sy, sz) 是三个方向分别放大。
        texture 可以临时换一张贴图，不写就用形状自己带的；都不带就是纯颜色。
        """
        pos = position if position is not None else (x, y, z)
        rot = rotation if rotation is not None else (rx, ry, rz)

        tex = texture if texture is not None else getattr(shape, "texture", None)

        glPushMatrix()
        glTranslatef(float(pos[0]), float(pos[1]), float(pos[2]))
        if rot[0]:
            glRotatef(float(rot[0]), 1.0, 0.0, 0.0)
        if rot[1]:
            glRotatef(float(rot[1]), 0.0, 1.0, 0.0)
        if rot[2]:
            glRotatef(float(rot[2]), 0.0, 0.0, 1.0)
        if scale is not None:
            if isinstance(scale, (int, float)):
                scale = (scale, scale, scale)
            glScalef(float(scale[0]), float(scale[1]), float(scale[2]))

        if tex is not None:
            tex.bind()
            if color is None and not getattr(shape, "bake_color", False):
                color = (255, 255, 255)      # 贴图模式下默认不染颜色，图才显真色
        else:
            glDisable(GL_TEXTURE_2D)

        shape.render(color)
        glPopMatrix()

    def text(self, message, x=12, y=10, size=20, color=(255, 255, 255)):
        """在画面上写一行字，x、y 是像素坐标，左上角是 (0, 0)。

        写的时候立刻就画上去，所以写完之后再截图也能拍到字。
        """
        _text.draw(self, [(str(message), int(x), int(y), int(size), tuple(color))])

    # ---------------- 键盘鼠标

    def key(self, name):
        """某个键现在有没有被按住，比如 win.key("w")、win.key("空格")。"""
        code = KEY_ALIAS.get(str(name).strip().lower())
        if code is None:
            return False
        return bool(pygame.key.get_pressed()[code])

    def mouse_position(self):
        return pygame.mouse.get_pos()

    def events(self):
        """这一帧收到的所有事件（pygame 的 event，和 pygame.event.get() 一样用）。"""
        return self.events_list

    # ---------------- 收尾

    def screenshot(self, path):
        """把当前画面存成图片（png/jpg 都行），画完东西、end() 之前调用。"""
        width, height = self.width, self.height
        glPixelStorei(GL_PACK_ALIGNMENT, 1)
        glFinish()
        data = glReadPixels(0, 0, width, height, GL_RGB, GL_UNSIGNED_BYTE)
        try:
            from PIL import Image
            img = Image.frombytes("RGB", (width, height), data)
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
            img.save(path)
        except ImportError:
            surface = pygame.image.fromstring(data, (width, height), "RGB")
            surface = pygame.transform.flip(surface, False, True)
            pygame.image.save(surface, path)

    def close(self):
        self.running = False
        pygame.quit()
