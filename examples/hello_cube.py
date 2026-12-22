# -*- coding: utf-8 -*-
"""fish3d 演示：一个能走动的 3D 小广场。

运行：python hello_cube.py
截图：python hello_cube.py --shot

操作：W A S D 走路，Q/E 升降，按住鼠标右键拖动转视角，Esc 退出。
"""

import os
import sys

import fish3d


def main():
    shot = "--shot" in sys.argv

    win = fish3d.Window(960, 640, "fish3d 演示 —— 我的 3D 世界", background=(28, 34, 46))
    cam = fish3d.Camera(win, position=(0.0, 5.5, 13.0), pitch=-16.0, speed=7.0)
    cam.look_at((0.0, 1.0, 0.0))

    ground = fish3d.Plane(size=30, cells=30, color=(70, 84, 72), color2=(80, 96, 82))
    grid = fish3d.Grid(size=30, step=2, color=(120, 138, 150))
    box = fish3d.Cube(1.6, fish3d.Colors["橙"])
    pillar = fish3d.Cube((0.8, 3.0, 0.8), fish3d.Colors["蓝"])
    ball = fish3d.Sphere(1.0, color=fish3d.Colors["粉"])
    sun = fish3d.Sphere(1.4, 18, 12, color=fish3d.Colors["黄"])

    frames = 0
    while win.running:
        win.begin()
        frames += 1

        win.draw(ground)
        win.draw(grid)
        win.draw(box, position=(0.0, 1.2, 0.0), ry=win.time * 55.0)
        win.draw(pillar, position=(-4.0, 1.5, -2.0))
        win.draw(pillar, position=(4.0, 1.5, -2.0))
        win.draw(ball, position=(3.5, 1.0, 2.5), y=0.0)
        win.draw(ball, position=(-3.5, 1.0, 2.5), y=0.0)
        win.draw(sun, position=(0.0, 7.5, -12.0))

        win.text("W/A/S/D 走路    Q/E 升降    按住鼠标右键拖动看四周    Esc 退出", 16, 14, 20)
        win.text("帧率 %d" % int(win.clock.get_fps()), 16, 44, 18, (255, 214, 120))
        win.text("位置 x=%.1f  y=%.1f  z=%.1f" % tuple(cam.position), 16, 70, 18, (180, 210, 235))

        if shot and frames >= 30:      # 自检模式：画够帧数存张图就退出
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "演示截图.png")
            win.screenshot(path)
            win.end()
            break

        win.end()

        if win.key("esc"):
            break

    win.close()


if __name__ == "__main__":
    main()
