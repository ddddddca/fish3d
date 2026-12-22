# fish3d

像 pygame 一样简单，但是 **3D** 的 Python 小游戏库。
一个窗口、几个方块、一个会走的相机，就能搭出 3D 小游戏。

底层用 pygame 开窗口 + OpenGL 画图形，所以只要显卡正常就能跑。

![素材演示](examples/素材截图.png)

同一个画面里有：贴图草地、贴图木箱、笑脸方块、从 `.obj` 读进来的小房子、蓝色球。

## 安装

从 GitHub 装：

```bash
pip install git+https://github.com/ddddddca/fish3d.git
```

或者下载源码，在文件夹里：

```bash
pip install .
```

装完在代码里 `import fish3d` 就能用。依赖会自动装：`pygame`、`PyOpenGL`。

## 十行起步

```python
import fish3d

win = fish3d.Window(900, 600, "我的 3D 世界")
cam = fish3d.Camera(win)                       # WASD 走，右键拖动看
ground = fish3d.Plane(size=24, cells=24)
box = fish3d.Cube(1.0, fish3d.Colors["橙"])

while win.running:
    win.begin()
    win.draw(ground)
    win.draw(box, position=(0, 0.5, 0), ry=win.time * 60)
    win.text("WASD 走动，按住鼠标右键拖动看四周", 12, 10)
    win.end()
```

## 一帧的固定写法

```python
while win.running:
    win.begin()     # 清屏、定透视、摆相机、收键盘鼠标
    ...画地面、画方块、写字...
    win.end()       # 显示到屏幕上
```

`win.dt` 是上一帧用的秒数，做速度计算用；`win.time` 是开窗到现在的秒数，做动画用。

## 能画的东西

| 形状 | 写法 | 说明 |
|---|---|---|
| 方块 | `fish3d.Cube(1.0, (255,148,64))` | 边长写数字，或写 `(宽, 高, 深)` |
| 地面 | `fish3d.Plane(size=30, cells=30)` | 小格子深浅交替，方便看出远近 |
| 球 | `fish3d.Sphere(radius=1.0)` | 可以调 `slices`、`stacks` 控制圆滑度 |
| 网格线 | `fish3d.Grid(size=30, step=1)` | 只有线，不受光照 |
| 坐标轴 | `fish3d.Axis(2.0)` | X 红、Y 绿、Z 蓝 |

画的时候可以临时换颜色、摆位置、转角度、缩放：

```python
win.draw(box, position=(2, 0.5, -3), rotation=(0, 45, 0), color=(120, 200, 255))
win.draw(box, x=0, y=0.5, z=0, ry=win.time * 60, scale=1.5)
```

坐标：**X 往右、Y 往上、Z 往屏幕外**。方块的原点在中心，所以想站在地上，Y 给高度的一半。

## 自定义素材

自己的图片、模型、声音都能直接用。

**贴图（图片）**

```python
grass = fish3d.Texture("素材/草地.png")                        # png / jpg / bmp 都行
ground = fish3d.Plane(34, 34, texture=grass, tile=10)           # tile=重复 10 遍

wood = fish3d.Texture("素材/木头.png")
box = fish3d.Cube(1.2, texture=wood)                            # 六个面都贴上
ball = fish3d.Sphere(1.0, texture=fish3d.Texture("地球.png"))    # 球面上铺开

win.draw(box, position=(0, 0.6, 0))
win.draw(box, position=(2, 0.6, 0), texture=other)              # 临时换图
win.draw(box, color=(255, 160, 160))                            # 传 color 就是给贴图染色
```

小技巧：`Texture(..., repeat=False)` 关掉平铺；`Texture(..., smooth=False)` 让图片像素化，做像素风用。

**模型（.obj）**

```python
house = fish3d.Model("素材/小房子.obj")                 # 最长边自动缩到 1，底部贴地
house = fish3d.Model("素材/小房子.obj", size=2.8)       # 最长边缩到 2.8
house = fish3d.Model("素材/小房子.obj", texture=wood)   # 模型没写贴图坐标也能自动摊平铺上
win.draw(house, position=(5, 0, 1), ry=-38)
```

Blender、Blockbench、MagicaVoxel 导出的 `.obj` 都能读；想让模型以中心为原点就传 `anchor="center"`。

**声音**

```python
ding = fish3d.Sound("素材/叮.wav")     # wav / ogg / mp3
ding.play()                            # 响一次
ding.play(loops=-1)                    # 循环播放
ding.stop()
```

没声卡、没声音设备时不会报错，只是不响。

## 相机

```python
cam = fish3d.Camera(win, position=(0, 5, 12), yaw=0, pitch=-16)
cam.look_at((0, 1, 0))      # 看向某个点
cam.position[0] += 1        # 也可以直接改位置
```

默认操作：`W/A/S/D` 前后左右、`Q/E` 下降上升、按住 **鼠标右键** 拖动转视角、方向键也能转、按住 `Shift` 加速。

## 键盘和鼠标

```python
if win.key("w"):            # 一直按住就是 True
    ...
if win.key("空格"):
    ...
for event in win.events():  # 想看"按下那一下"，用事件
    if event.type == pygame.KEYDOWN:
        ...
```

支持的按键名：`w a s d q e r f`、`up down left right`（也认 `上下左右`）、`空格`、`回车`、`shift`、`ctrl`、`esc`。

## 写字

```python
win.text("分数：10", 16, 14, 20, (255, 214, 120))   # 文字, x, y, 字号, 颜色
```

像素坐标，左上角是 (0, 0)，中文没问题。

## 存截图

```python
win.screenshot("截图.png")   # 画完东西、win.end() 之前调用
```

## 例子里还有

- `examples/hello_cube.py`：能走动的 3D 小广场
- `examples/walk_game.py`：小游戏，走过去吃方块，有分数和计时

直接 `python examples/hello_cube.py` 就能跑。

## 常见问题

**窗口一闪就退**：多半是没写 `while win.running:` 循环，或者循环里没调 `win.begin()`。

**很卡**：把 `Window(..., fps=60)` 里的 fps 调低，或者把 `Plane` 的 `cells` 调小、`Sphere` 的 `slices/stacks` 调小。

**黑屏没东西**：检查相机位置是不是被埋在地下了，或者物体是不是在相机背后。

**想要贴图、模型文件**：这一版故意只做「纯颜色 + 光照」，够搭小游戏。要贴图可以下一步加 `Texture`。
