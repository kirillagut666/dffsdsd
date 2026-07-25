from __future__ import annotations

from game.src.weapons.base import Weapon, WeaponSpec


class Pistol(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("Pistol", 22, 4.0, 1.0, 1.0, 0.035, 12, 84, 950, 0.8, 650, 1, 0.93, False))


class SMG(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("SMG", 13, 13.0, 1.5, 1.4, 0.08, 32, 160, 880, 0.7, 550, 1, 0.82, True))


class AssaultRifle(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("Assault Rifle", 19, 9.0, 1.8, 1.7, 0.055, 30, 150, 1050, 0.9, 760, 2, 0.88, True))


class Shotgun(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("Shotgun", 8, 1.2, 2.2, 4.0, 0.18, 8, 48, 780, 0.45, 330, 1, 0.64, False))


class SniperRifle(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("Sniper Rifle", 90, 0.85, 2.4, 6.0, 0.01, 5, 30, 1500, 1.2, 1200, 4, 0.99, False))


class MachineGun(Weapon):
    def __init__(self) -> None:
        super().__init__(WeaponSpec("Machine Gun", 17, 12.0, 3.6, 2.4, 0.095, 75, 225, 980, 0.85, 700, 2, 0.78, True))


def default_arsenal() -> list[Weapon]:
    return [Pistol(), SMG(), AssaultRifle(), Shotgun(), SniperRifle(), MachineGun()]
