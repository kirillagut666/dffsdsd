# Architecture

## Dependency diagram

```text
main -> core.game
core.game -> settings, events, resources, systems, maps, entities, enemies, effects, ui, weapons
entities -> components, weapons, systems.input_manager
enemies -> components, weapons
weapons -> projectile
maps -> utils.spatial_hash
ui -> entities.player
resources -> pygame assets
systems -> settings/resources as needed
```

Dependencies point inward to stable data objects and outward only through constructor injection. Runtime orchestration is centralized in `Game`, while gameplay behavior stays in small domain classes.

## Folder structure

- `game/assets`: images, sounds, music, and fonts.
- `game/src/core`: bootstrapping, constants, settings, and game orchestration.
- `game/src/components`: composable transform and vital-stat data.
- `game/src/entities`: player gameplay composition.
- `game/src/weapons`: weapon hierarchy and projectiles.
- `game/src/enemies`: enemy factory and finite-state AI.
- `game/src/maps`: tile arena, collisions, loot zones, spawn zones, navigation-ready geometry.
- `game/src/effects`: particles for blood, sparks, smoke-like bursts, hit feedback, and impacts.
- `game/src/systems`: input, audio, camera, save, and future system services.
- `game/src/ui`: HUD and in-game overlays.
- `game/src/utils`: spatial hash and object pool utilities.

## Class structure

- `Game`: owns the game loop, scene flow, update order, collisions, and rendering.
- `SettingsManager`: loads/saves configurable resolution, fullscreen, volumes, sensitivity, and FPS cap.
- `ResourceManager`: caches converted images, sounds, fonts, and generated surfaces.
- `InputManager`: normalizes keyboard, mouse, sprint, roll, reload, shooting, and switching input.
- `Camera`: follows the player, clamps to world bounds, and produces camera shake.
- `SaveManager`: stores statistics such as kills, victories, deaths, and best time.
- `TileMap`: builds the arena, walls, doors, destructibles, loot, spawn zones, and spatial hash.
- `VitalStats` and `Transform`: reusable components for entities.
- `Player`: handles movement, sprint, roll, aim, shooting, reload, switching, health, armor, stamina, damage, iframes, and death.
- `Weapon`: base class for fire rate, reloads, recoil/spread data, magazine, reserve ammo, projectiles, penetration, and trigger behavior.
- `Pistol`, `SMG`, `AssaultRifle`, `Shotgun`, `SniperRifle`, `MachineGun`: concrete weapons configured by `WeaponSpec`.
- `Enemy`: finite-state AI for patrol, seek, attack, reload, and retreat.
- `ParticleSystem`: effect bursts for bullet impacts, blood, sparks, and hit reactions.
- `Hud`: HP, armor, stamina, ammo, reload progress, crosshair, FPS, enemy count, timer, minimap, and objective.
- `SpatialHash`: broad-phase collision acceleration.
- `ObjectPool`: reusable allocation primitive for future high-frequency effects/projectiles.
