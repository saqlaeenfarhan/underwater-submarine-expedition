# Underwater Submarine Expedition

A standalone 3D deep-sea exploration and survival game built in Python with PyOpenGL and FreeGLUT.

Pilot a research submarine through a dark underwater abyss, manage oxygen, battery, and hull integrity, evade patrolling sharks and tethered sea mines, and retrieve all 5 floating scientific research pods back to the seabed Research Base.

## Features

- **Full 3D Submarine Flight & Maneuvering**: Forward/reverse thrust (`W`/`S`), tilted 3D steering (`A`/`D`), vertical depth control (`Space`/`C`), free 360° roll (`Q`/`E`), and battery-powered **Turbo Boost** (`B`).
- **5-Propeller Thruster System**: Main rear propeller, differential side turning thrusters, and vertical wing roll/lift rotors that respond dynamically to your controls.
- **Real-Time Directional Underwater Flashlight (`L`)**: Per-vertex Gouraud-shaded ocean floor, abyssal walls, shipwreck, hydrothermal vents, rock spires, coral, marine life, and research pods illuminated wherever you aim.
- **Mechanical Claw & Research Base Docking (`F`)**: Pick up floating research pods with the underside pincer claw and return them to the glowing Research Base pad.
- **Survival Systems (Hull, Oxygen & Battery)**:
  - **Oxygen (`O2`)** drains faster at deeper depths.
  - **Battery (`BAT`)** powers the high-beam flashlight and turbo boost.
  - **Hull (`HULL`)** takes damage from sea mines and sharks.
  - Hover over the cyan **Research Base** to automatically recharge Oxygen, Battery, and repair Hull integrity.
- **Underwater Hazards & Living Ocean**:
  - 6 bobbing tethered **sea mines** with knockback detonation and respawn cooldowns.
  - 2 patrolling **abyssal sharks** that chase intruders outside the base safe zone.
  - 8 bioluminescent **fish** that dart faster when approached, **hydrothermal seabed vents**, rising **bubbles**, a **sunken shipwreck**, and a rippling **water surface**.
- **Tactical HUD & Navigation**:
  - Live **2D Sonar Minimap** with sweeping radar line, base marker, pod blips, hazard blips, and submarine heading pip.
  - **Live Target Compass** (distance & relative direction to nearest pod or Research Base), **Vertical Depth Gauge**, **5-Segment Mission Progress Bar**, **Timer**, **Score**, **Star Rating**, **Pause (`P`)**, and **Help Overlay (`H`)**.

## Controls

| Key / Input | Action |
|---|---|
| `W` / `S` | Move forward / backward |
| `A` / `D` | Steer left / right (relative to submarine tilt) |
| `Space` / `C` | Rise / descend |
| `Q` / `E` | Free 360° roll left / right |
| `B` | Toggle Turbo Boost (uses Battery) |
| `L` | Toggle Underwater Flashlight (uses Battery) |
| `F` | Use Claw to collect nearby pod or deposit at Research Base |
| `Arrow Keys` | Orbit camera and adjust camera height |
| `Right-Click` | Switch camera mode (Follow / Arena Overview / First-Person Cockpit) |
| `P` | Pause / Resume game |
| `H` | Toggle in-game Controls & Tips overlay |
| `R` | Reset submarine pose (or restart after Mission Complete / Game Over) |

## Running the Game

Requires Python 3 with `PyOpenGL` and `FreeGLUT`:

```bash
python submarine_expedition.py
```
