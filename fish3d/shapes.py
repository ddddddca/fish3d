# -*- coding: utf-8 -*-
"""各种 3D 形状：方块、地面、球、网格线、坐标轴，还有从 .obj 文件加载的模型。

每个形状都自带颜色，也可以给它一张贴图（fish3d.Texture）。
"""

import math
import os
import weakref

from OpenGL.GL import *

_ALL_SHAPES = weakref.WeakSet()


def reset_lists():
    """换新窗口时调用：旧窗口里编译的列表已经不认了，要让它们重新编译。"""
    for shape in list(_ALL_SHAPES):
        shape._list = None


def _set_color(color):
    glColor4f(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 1.0)


WHITE = (255, 255, 255)


class Shape(object):
    """所有形状的父类：有颜色、可以带贴图，负责真正画出点线面。

    第一次画的时候会把形状编译成显卡里的"显示列表"，后面再画就只是调一下，
    所以画很多个方块、球也不会卡。
    """

    lit = True          # True 表示受光照影响，False 表示自己发亮（线条用）
    bake_color = False  # True 表示颜色已经画进列表里了（地面、坐标轴）

    def __init__(self, color=(235, 235, 235), texture=None):
        self.color = tuple(color)
        self.texture = texture
        self._list = None
        _ALL_SHAPES.add(self)

    def _get_list(self):
        if self._list is None:
            self._list = glGenLists(1)
            glNewList(self._list, GL_COMPILE)
            self.build()
            glEndList()
        return self._list

    def render(self, color=None):
        c = self.color if color is None else tuple(color)
        if not self.lit:
            glDisable(GL_LIGHTING)
        if not self.bake_color:
            _set_color(c)
        glCallList(self._get_list())
        if not self.lit:
            glEnable(GL_LIGHTING)

    def build(self):
        raise NotImplementedError("子类要实现 build()")


class Cube(Shape):
    """方块。size 写一个数字是正方体，写 (宽, 高, 深) 是长方体。

    方块的中心在它的原点，所以想让它站在地上，Y 要给高度的一半。
    给了贴图的话，六个面都铺同一张图。
    """

    def __init__(self, size=1.0, color=(235, 235, 235), texture=None):
        super(Cube, self).__init__(color, texture)
        if isinstance(size, (int, float)):
            size = (size, size, size)
        self.size = tuple(float(s) for s in size)
        self.hx = self.size[0] / 2.0
        self.hy = self.size[1] / 2.0
        self.hz = self.size[2] / 2.0

    def build(self):
        hx, hy, hz = self.hx, self.hy, self.hz
        glBegin(GL_QUADS)

        glNormal3f(0, 1, 0)                                   # 顶面
        glTexCoord2f(0, 0); glVertex3f(-hx, hy, -hz)
        glTexCoord2f(1, 0); glVertex3f(hx, hy, -hz)
        glTexCoord2f(1, 1); glVertex3f(hx, hy, hz)
        glTexCoord2f(0, 1); glVertex3f(-hx, hy, hz)

        glNormal3f(0, -1, 0)                                  # 底面
        glTexCoord2f(0, 0); glVertex3f(-hx, -hy, hz)
        glTexCoord2f(1, 0); glVertex3f(hx, -hy, hz)
        glTexCoord2f(1, 1); glVertex3f(hx, -hy, -hz)
        glTexCoord2f(0, 1); glVertex3f(-hx, -hy, -hz)

        glNormal3f(0, 0, 1)                                   # 前面
        glTexCoord2f(0, 0); glVertex3f(-hx, -hy, hz)
        glTexCoord2f(1, 0); glVertex3f(hx, -hy, hz)
        glTexCoord2f(1, 1); glVertex3f(hx, hy, hz)
        glTexCoord2f(0, 1); glVertex3f(-hx, hy, hz)

        glNormal3f(0, 0, -1)                                  # 后面
        glTexCoord2f(0, 0); glVertex3f(hx, -hy, -hz)
        glTexCoord2f(1, 0); glVertex3f(-hx, -hy, -hz)
        glTexCoord2f(1, 1); glVertex3f(-hx, hy, -hz)
        glTexCoord2f(0, 1); glVertex3f(hx, hy, -hz)

        glNormal3f(1, 0, 0)                                   # 右面
        glTexCoord2f(0, 0); glVertex3f(hx, -hy, hz)
        glTexCoord2f(1, 0); glVertex3f(hx, -hy, -hz)
        glTexCoord2f(1, 1); glVertex3f(hx, hy, -hz)
        glTexCoord2f(0, 1); glVertex3f(hx, hy, hz)

        glNormal3f(-1, 0, 0)                                  # 左面
        glTexCoord2f(0, 0); glVertex3f(-hx, -hy, -hz)
        glTexCoord2f(1, 0); glVertex3f(-hx, -hy, hz)
        glTexCoord2f(1, 1); glVertex3f(-hx, hy, hz)
        glTexCoord2f(0, 1); glVertex3f(-hx, hy, -hz)

        glEnd()


class Plane(Shape):
    """一块正方形地面，切成小格子，深浅交替，走路时能看出远近。

    给了贴图的话，会用贴图代替深浅格子；tile 控制图重复几遍。
    """

    bake_color = True          # 每个小格子颜色不一样，所以颜色要画进列表里

    def __init__(self, size=20.0, cells=20, color=(72, 86, 74), color2=None,
                 texture=None, tile=1.0):
        super(Plane, self).__init__(color, texture)
        self.size = float(size)
        self.cells = max(1, int(cells))
        self.tile = float(tile)
        if color2 is None:
            color2 = (min(255, color[0] + 10), min(255, color[1] + 10), min(255, color[2] + 10))
        self.color2 = tuple(color2)

    def build(self):
        n = self.cells
        step = self.size / n
        half = self.size / 2.0
        textured = self.texture is not None
        glNormal3f(0, 1, 0)
        glBegin(GL_QUADS)
        for i in range(n):
            for j in range(n):
                if textured:
                    _set_color(WHITE)
                else:
                    _set_color(self.color if (i + j) % 2 == 0 else self.color2)
                u0 = self.tile * i / n
                u1 = self.tile * (i + 1) / n
                v0 = self.tile * j / n
                v1 = self.tile * (j + 1) / n
                x0 = -half + i * step
                z0 = -half + j * step
                x1 = x0 + step
                z1 = z0 + step
                glTexCoord2f(u0, v0); glVertex3f(x0, 0, z0)
                glTexCoord2f(u1, v0); glVertex3f(x1, 0, z0)
                glTexCoord2f(u1, v1); glVertex3f(x1, 0, z1)
                glTexCoord2f(u0, v1); glVertex3f(x0, 0, z1)
        glEnd()


class Sphere(Shape):
    """球。切片越多越圆，也越吃显卡。"""

    def __init__(self, radius=1.0, slices=24, stacks=16, color=(120, 180, 240), texture=None):
        super(Sphere, self).__init__(color, texture)
        self.radius = float(radius)
        self.slices = max(3, int(slices))
        self.stacks = max(2, int(stacks))

    def build(self):
        r = self.radius
        for i in range(self.stacks):
            lat0 = math.pi * (-0.5 + float(i) / self.stacks)
            lat1 = math.pi * (-0.5 + float(i + 1) / self.stacks)
            y0, y1 = math.sin(lat0) * r, math.sin(lat1) * r
            r0, r1 = math.cos(lat0) * r, math.cos(lat1) * r
            v0 = float(i) / self.stacks
            v1 = float(i + 1) / self.stacks
            glBegin(GL_QUAD_STRIP)
            for j in range(self.slices + 1):
                u = float(j) / self.slices
                lng = 2.0 * math.pi * j / self.slices
                cx, cz = math.cos(lng), math.sin(lng)
                glNormal3f(cx * math.cos(lat0), math.sin(lat0), cz * math.cos(lat0))
                glTexCoord2f(u, v0)
                glVertex3f(cx * r0, y0, cz * r0)
                glNormal3f(cx * math.cos(lat1), math.sin(lat1), cz * math.cos(lat1))
                glTexCoord2f(u, v1)
                glVertex3f(cx * r1, y1, cz * r1)
            glEnd()


class Grid(Shape):
    """地面上的网格线，不放也行，放了更有空间感。"""

    lit = False

    def __init__(self, size=20.0, step=1.0, color=(120, 134, 160)):
        super(Grid, self).__init__(color)
        self.size = float(size)
        self.step = max(0.1, float(step))

    def build(self):
        half = self.size / 2.0
        y = 0.012                      # 比地面高一点点，免得和地面打架闪烁
        n = int(round(self.size / self.step))
        glBegin(GL_LINES)
        for i in range(n + 1):
            p = -half + i * self.step
            glVertex3f(p, y, -half)
            glVertex3f(p, y, half)
            glVertex3f(-half, y, p)
            glVertex3f(half, y, p)
        glEnd()


class Axis(Shape):
    """坐标轴：X 红、Y 绿、Z 蓝。调方向的时候很好用。"""

    lit = False
    bake_color = True

    def __init__(self, length=2.0, color=(200, 200, 200)):
        super(Axis, self).__init__(color)
        self.length = float(length)

    def build(self):
        n = self.length
        glBegin(GL_LINES)
        glColor4f(1, 0.25, 0.25, 1)
        glVertex3f(0, 0, 0)
        glVertex3f(n, 0, 0)
        glColor4f(0.3, 1, 0.4, 1)
        glVertex3f(0, 0, 0)
        glVertex3f(0, n, 0)
        glColor4f(0.35, 0.5, 1, 1)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, n)
        glEnd()


class Model(Shape):
    """从 .obj 文件加载的模型（Blender、Blockbench 都能导出）。

        house = fish3d.Model("小房子.obj")
        win.draw(house, position=(0, 0, 0))

    默认会把最长边缩放到 size（默认 1），并且让模型底部正好落在 y=0，
    所以 position=(x, 0, z) 就是"把它放在地上"。
    """

    def __init__(self, path, color=(235, 235, 235), size=1.0, texture=None, anchor="bottom"):
        super(Model, self).__init__(color, texture)
        self.path = path
        self.tris = []
        self._load(path, float(size), anchor)

    # ---------------- 读文件

    def _load(self, path, size, anchor):
        if not os.path.exists(path):
            raise FileNotFoundError("找不到模型文件：%s" % path)

        verts, uvs, norms, faces = [], [], [], []
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                tag = parts[0]
                if tag == "v" and len(parts) >= 4:
                    verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
                elif tag == "vt" and len(parts) >= 3:
                    uvs.append((float(parts[1]), float(parts[2])))
                elif tag == "vn" and len(parts) >= 4:
                    norms.append((float(parts[1]), float(parts[2]), float(parts[3])))
                elif tag == "f" and len(parts) >= 4:
                    face = []
                    for token in parts[1:]:
                        bits = token.split("/")
                        vi = int(bits[0])
                        ti = int(bits[1]) if len(bits) > 1 and bits[1] else 0
                        ni = int(bits[2]) if len(bits) > 2 and bits[2] else 0
                        face.append((vi, ti, ni))
                    faces.append(face)

        if not verts or not faces:
            raise ValueError("这个 .obj 里没读到顶点或面：%s" % path)

        count_v, count_t, count_n = len(verts), len(uvs), len(norms)

        def fix(index, total):
            if index < 0:
                return total + index
            return index - 1

        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        zs = [v[2] for v in verts]
        cx = (min(xs) + max(xs)) / 2.0
        cz = (min(zs) + max(zs)) / 2.0
        if anchor == "center":
            cy = (min(ys) + max(ys)) / 2.0
        elif anchor == "top":
            cy = max(ys)
        elif anchor == "none":
            cx = cy = cz = 0.0
        else:                                   # 默认：底部贴地
            cy = min(ys)
        longest = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) or 1.0
        factor = (size / longest) if size else 1.0

        tris = []
        for face in faces:
            for k in range(1, len(face) - 1):        # 多边形拆成三角形
                tri = []
                for vi, ti, ni in (face[0], face[k], face[k + 1]):
                    p = verts[fix(vi, count_v)]
                    pos = ((p[0] - cx) * factor, (p[1] - cy) * factor, (p[2] - cz) * factor)
                    if ti and 0 <= fix(ti, count_t) < count_t:
                        uv = uvs[fix(ti, count_t)]
                    else:
                        # 模型里没写贴图坐标，就按俯视摊平算一个，贴上图也不会是一整块纯色
                        uv = (pos[0] * 0.5 + 0.5, pos[2] * 0.5 + 0.5)
                    if ni and 0 <= fix(ni, count_n) < count_n:
                        nor = norms[fix(ni, count_n)]
                    else:
                        nor = None
                    tri.append((pos, uv, nor))
                if tri[0][2] is None:                # 没做法线，就按这个面算一个
                    a, b, c = tri[0][0], tri[1][0], tri[2][0]
                    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
                    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                    nx = uy * vz - uz * vy
                    ny = uz * vx - ux * vz
                    nz = ux * vy - uy * vx
                    length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                    nor = (nx / length, ny / length, nz / length)
                    tri = [(p, uv, nor) for p, uv, _ in tri]
                tris.append(tri)

        self.tris = tris

    # ---------------- 画出来

    def build(self):
        glBegin(GL_TRIANGLES)
        for tri in self.tris:
            for pos, uv, nor in tri:
                if nor:
                    glNormal3f(nor[0], nor[1], nor[2])
                glTexCoord2f(uv[0], uv[1])
                glVertex3f(pos[0], pos[1], pos[2])
        glEnd()
