# -*- coding: utf-8 -*-
"""fish3d 演示：用自己准备的素材（贴图 + .obj 模型）搭一个小院。

运行：python texture_demo.py
截图：python texture_demo.py --shot

素材就放在同目录的 素材 文件夹里，换成你自己的图片、模型也能直接用。
"""

import os
import sys

import fish3d

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "素材")


def asset(name):
    return os.path.join(ASSETS, name)


def main():
    shot = "--shot" in sys.argv

    win = fish3d.Window(960, 640, "fish3d —— 自定义素材", background=(30, 36, 48))
    cam = fish3d.Camera(win, position=(0.0, 4.6, 13.2), pitch=-14.0, speed=6.5)
    cam.look_at((0.6, 1.0, 0.0))

    # ---- 素材：两张贴图 + 一个模型
    grass = fish3d.Texture(asset("草地.png"), repeat=True)
    wood = fish3d.Texture(asset("木头.png"), repeat=True)
    face = fish3d.Texture(asset("笑脸.png"), repeat=False)

    ground = fish3d.Plane(size=34, cells=34, texture=grass, tile=10)
    crate = fish3d.Cube(1.2, texture=wood)
    box_face = fish3d.Cube(1.6, texture=face)
    house = fish3d.Model(asset("小房子.obj"), texture=wood, size=2.8)
    ball = fish3d.Sphere(0.9, color=fish3d.Colors["蓝"])
    ding = fish3d.Sound(asset("叮.wav"))

    frames = 0
    space_was_down = False
    while win.running:
        win.begin()
        frames += 1

        # 按空格放一声"叮"（按下那一下响一次，按住不会一直响）
        space_down = win.key("空格")
        if space_down and not space_was_down:
            ding.play()
        space_was_down = space_down

        win.draw(ground)

        # 木箱子围一小圈
        for i, (x, z) in enumerate([(-3.2, -2.0), (-2.0, -1.2), (-3.6, -0.2),
                                    (2.6, -2.2), (3.4, -0.8)]):
            win.draw(crate, position=(x, 0.6, z), ry=i * 24.0)

        # 中间那个会转的笑脸方块
        win.draw(box_face, position=(0.0, 1.2, 0.6), ry=win.time * 45.0)

        # 用 .obj 加载的小房子
        win.draw(house, position=(5.2, 0.0, 1.2), ry=-38.0)

        win.draw(ball, position=(-6.0, 0.9, 2.6))

        win.text("素材：素材\\草地.png 铺地，素材\\木头.png 贴箱子，素材\\笑脸.png 贴中间方块", 16, 14, 20)
        win.text("模型：素材\\小房子.obj（用 fish3d.Model 读进来）", 16, 44, 20, (255, 214, 120))
        win.text("WASD 走 · Q/E 升降 · 空格叮一下 · 右键拖动看 · Esc 退出", 16, 610, 18, (170, 200, 225))

        if shot and frames >= 30:
            win.screenshot(os.path.join(HERE, "素材截图.png"))
            win.end()
            break

        win.end()

        if win.key("esc"):
            break

    win.close()


if __name__ == "__main__":
    main()
