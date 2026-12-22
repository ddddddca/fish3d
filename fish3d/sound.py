# -*- coding: utf-8 -*-
"""自定义素材之二：声音。放个 wav/ogg/mp3 就能响。

    hit = fish3d.Sound("叮.wav")
    hit.play()
"""

import os

import pygame


class Sound(object):
    """一个音效。没声卡、没装声道的时候也不会让游戏崩掉，只是不响。"""

    def __init__(self, path, volume=0.8):
        self.path = path
        self.volume = float(volume)
        self._sound = None
        self._failed = False

    def _prepare(self):
        if self._sound is not None or self._failed:
            return self._sound
        try:
            if not os.path.exists(self.path):
                raise FileNotFoundError(self.path)
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._sound = pygame.mixer.Sound(self.path)
            self._sound.set_volume(self.volume)
        except Exception:
            self._failed = True
            self._sound = None
        return self._sound

    def play(self, loops=0):
        sound = self._prepare()
        if sound is not None:
            try:
                sound.play(loops=loops)
            except Exception:
                pass

    def stop(self):
        sound = self._prepare()
        if sound is not None:
            try:
                sound.stop()
            except Exception:
                pass

    def __repr__(self):
        return "Sound(%r)" % self.path
