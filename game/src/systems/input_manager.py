from __future__ import annotations

import pygame
from pygame.math import Vector2


class InputManager:
    def __init__(self) -> None:
        self.quit_requested = False
        self.pause_pressed = False
        self.reload_pressed = False
        self.roll_pressed = False
        self.switch_delta = 0
        self.shooting = False
        self.mouse_position = Vector2()
        self.move_axis = Vector2()
        self.sprint = False

    def process(self) -> None:
        self.pause_pressed = False
        self.reload_pressed = False
        self.roll_pressed = False
        self.switch_delta = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_requested = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.pause_pressed = True
                elif event.key == pygame.K_r:
                    self.reload_pressed = True
                elif event.key == pygame.K_SPACE:
                    self.roll_pressed = True
                elif event.key in (pygame.K_q, pygame.K_1):
                    self.switch_delta = -1
                elif event.key in (pygame.K_e, pygame.K_2):
                    self.switch_delta = 1
            elif event.type == pygame.MOUSEWHEEL:
                self.switch_delta = -event.y
        keys = pygame.key.get_pressed()
        self.move_axis.update(
            (keys[pygame.K_d] or keys[pygame.K_RIGHT])
            - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
            (keys[pygame.K_s] or keys[pygame.K_DOWN])
            - (keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        if self.move_axis.length_squared() > 1:
            self.move_axis.normalize_ip()
        self.sprint = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        self.shooting = pygame.mouse.get_pressed(3)[0]
        self.mouse_position.update(pygame.mouse.get_pos())
