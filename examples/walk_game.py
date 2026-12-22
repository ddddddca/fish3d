# -*- coding: utf-8 -*-
"""fish3d 小游戏：在草地上走过去吃掉金色的方块，60 秒看你能吃几个。

运行：python walk_game.py
截图：python walk_game.py --shot

操作：W A S D 走，按住鼠标右键转动视角，Esc 退出。
"""

import math
import os
import random
import sys

import fish3d

TIME_LIMIT = 60.0


def main():
    shot = "--shot" in sys.argv

    win = fish3d.Window(900, 620, "fish3d 小游戏 —— 吃方块", background=(22, 28, 40))
    cam = fish3d.Camera(win, position=(0.0, 2.4, 10.0), pitch=-8.0, speed=7.5)

    ground = fish3d.Plane(size=40, cells=40, color=(64, 82, 68), color2=(74, 92, 76))
    grid = fish3d.Grid(size=40, step=2, color=(110, 128, 138))
    coin = fish3d.Cube(0.7, fish3d.Colors["黄"])
    tree = fish3d.Cube((0.6, 2.6, 0.6), fish3d.Colors["棕"])

    rng = random.Random(20261221)
    coins = []
    for _ in range(8):
        coins.append([rng.uniform(-16, 16), rng.uniform(-16, 16)])

    trees = [(-8.0, -6.0), (7.0, -9.0), (-13.0, 4.0), (12.0, 6.0)]

    score = 0
    start = win.time
    frames = 0
    over = False

    while win.running:
        win.begin()
        frames += 1

        # 撞到金币就吃
        px, pz = cam.position[0], cam.position[2]
        for c in coins:
            if math.hypot(px - c[0], pz - c[1]) < 1.1:
                score += 1
                c[0] = rng.uniform(-16, 16)
                c[1] = rng.uniform(-16, 16)

        win.draw(ground)
        win.draw(grid)
        for t in trees:
            win.draw(tree, position=(t[0], 1.3, t[1]))

        for i, c in enumerate(coins):
            bob = math.sin(win.time * 2.0 + i) * 0.15
            win.draw(coin, position=(c[0], 0.7 + bob, c[1]), ry=win.time * 90.0)

        left = max(0.0, TIME_LIMIT - (win.time - start))
        win.text("分数 %d" % score, 18, 14, 26, (255, 214, 120))
        win.text("剩余 %.0f 秒" % left, 18, 50, 22)
        win.text("W/A/S/D 走    按住鼠标右键转视角    Esc 退出", 18, 580, 18, (170, 200, 225))

        if left <= 0 and not over:
            over = True
            win.text("时间到！按 Esc 离开，重开再跑一次吧", 250, 280, 28, (255, 230, 160))

        if shot and frames >= 30:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "游戏截图.png")
            win.screenshot(path)
            win.end()
            break

        win.end()

        if win.key("esc"):
            break

    win.close()


if __name__ == "__main__":
    main()
