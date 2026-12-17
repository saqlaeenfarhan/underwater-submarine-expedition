# Underwater Submarine Expedition

A 3D underwater submarine exploration game built with Python and PyOpenGL.

## Group Members & Feature Distribution

- **Member 1 — Saqlaeen Farhan** *(Implemented)*
  - **WASD Movement & Steering**: Move forward/backward along the submarine's 3D heading and steer left/right relative to the submarine's tilt angle.
  - **Vertical Movement**: Rise and descend through the underwater arena (`Space` / `C`) to reach objects at different depths.
  - **Submarine Roll**: Free 360° roll around the submarine's forward axis (`Q` / `E`).
- **Member 2 — Rafid Tahsin** *(Hooks ready)*
  - Propeller animation linked to `W` / `S` movement
  - Spotlight toggle (`L`)
  - Claw collection and deposit (`F`)
- **Member 3 — Muskan Agarwal** *(Hooks ready)*
  - Swimming fish animation
  - Rising bubbles animation
  - Research-object deposit counter and mission completion

## Controls

| Key / Input | Action |
|---|---|
| `W` / `S` | Move forward / backward |
| `A` / `D` | Steer left / right (relative to submarine tilt) |
| `Space` / `C` | Rise / descend |
| `Q` / `E` | Roll left / right |
| `Arrow Keys` | Orbit camera and adjust camera height |
| `Right-Click` | Switch camera mode (Third-Person Follow / Arena Overview / First-Person Cockpit) |
| `R` | Reset submarine position and orientation |

## Running the Game

Requires Python 3 with `PyOpenGL` and `FreeGLUT`:

```bash
python underwater_submarine_expedition.py
```
