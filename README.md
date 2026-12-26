# Underwater Submarine Expedition

A 3D underwater submarine exploration game built with Python and PyOpenGL.

## Group Members & Feature Distribution

- **Member 1 — Saqlaeen Farhan** *(Implemented)*
  - **WASD Movement & Steering**: Move forward/backward along the submarine's 3D heading and steer left/right relative to the submarine's tilt angle.
  - **Vertical Movement**: Rise and descend through the underwater arena (`Space` / `C`) to reach objects at different depths.
  - **Submarine Roll**: Free 360° roll around the submarine's forward axis (`Q` / `E`).
- **Member 2 — Rafid Tahsin** *(Implemented)*
  - **Propeller & Thruster Animation**: Main rear propeller spins on `W` / `S`, differential side thrusters spin on `A` / `D`, and vertical wing thrusters spin on `Q` / `E` and `Space` / `C`, stopping when stationary.
  - **Spotlight Control**: Toggle the real-time 3D underwater flashlight on/off with `L` to illuminate the dark abyss.
  - **Claw Collection & Deposit**: Collect nearby research pods with `F` (attaches visibly to the claw) and deposit them at the Research Base with `F`.
- **Member 3 — Muskan Agarwal** *(Implemented)*
  - **Swimming Fish Animation**: 3D bioluminescent fish swim automatically along back-and-forth and looped paths with wagging tails.
  - **Rising Bubbles Animation**: Bubbles rise automatically from seabed vents and behind the submarine, recycling from the top back to the bottom.
  - **Research-Object Count, Progression Bar & Mission Completion**: Tracks returned objects on the HUD (`0 / 5` → `5 / 5`) with a 5-segment progression bar (`0%–100%`), displays deposited pods on the base, and triggers a mission-complete banner and pulsing gold/emerald state when all 5 are delivered.

## Controls

| Key / Input | Action |
|---|---|
| `W` / `S` | Move forward / backward |
| `A` / `D` | Steer left / right (relative to submarine tilt) |
| `Space` / `C` | Rise / descend |
| `Q` / `E` | Roll left / right |
| `L` | Toggle spotlight beam on / off |
| `F` | Use claw to collect nearby object or deposit at Research Base |
| `Arrow Keys` | Orbit camera and adjust camera height |
| `Right-Click` | Switch camera mode (Third-Person Follow / Arena Overview / First-Person Cockpit) |
| `R` | Reset submarine position and orientation |

## Running the Game

Requires Python 3 with `PyOpenGL` and `FreeGLUT`:

```bash
python submarine_expedition.py
```
