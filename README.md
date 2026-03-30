# Solar System Orbits

A physics-based 2D animation of all 8 planets orbiting the Sun, using Kepler's equation with real orbital elements at J2000.0.

![Solar System Orbital Simulation](solar-system-orbits.gif)

---

## Features

- **Kepler's equation** solved via Newton–Raphson iteration at every time step (`M = E − e sin E`)
- **All 8 planets** with heliocentric elliptical orbits, Sun at one focus
- **Orbital orientation** via longitude of perihelion (ω̃) — each orbit correctly rotated in the ecliptic plane
- **Inner solar system inset** — zoomed view of Mercury, Venus, Earth, and Mars (±2 AU)
- **Exaggerated eccentricities** for visual clarity — true values shown in HUD; relative ordering preserved (Mercury > Mars > Saturn > Jupiter > Uranus > Earth > Venus > Neptune)
- **True heliocentric distances** computed from a separate Kepler solve using real eccentricities (independent of the visual orbit shape)
- **HUD readouts** — current date, elapsed years, and true distances for Earth, Mars, and Jupiter
- **Planet trails** — each planet leaves a fading trail proportional to its orbital speed
- **Orbital guide ellipses** — dashed background ellipses for all 8 planets
- **10-year simulation** starting from J2000.0 (January 1, 2000)

---

## Known simplifications

| What is omitted | Why it matters |
|---|---|
| Orbital inclinations | Planets have inclinations up to ~7° to the ecliptic; this is a 2D projection |
| Nodal regression | Ascending nodes of each orbit precess over thousands of years |
| Planetary perturbations | Mutual gravitational interactions cause measurable orbital deviations |
| Relativistic precession | Mercury's ~43″/century GR contribution is not included |
| Dwarf planets & moons | Pluto, Ceres, and planetary satellites are omitted |

---

## How to run

```bash
# Install dependencies
pip install numpy matplotlib pillow

# Run the simulation (opens interactive window)
python3 solar-system-orbits.py
```

To save a GIF, uncomment the `anim.save(...)` line in the script before running.

---

## Requirements

- Python 3.8+
- numpy
- matplotlib
- pillow

---

## References

- [Kepler's equation — Wikipedia](https://en.wikipedia.org/wiki/Kepler%27s_equation)
- [Orbital elements — Wikipedia](https://en.wikipedia.org/wiki/Orbital_elements)
- [J2000.0 epoch — Wikipedia](https://en.wikipedia.org/wiki/Epoch_(astronomy)#J2000.0)
- [Orbital mechanics — Wikipedia](https://en.wikipedia.org/wiki/Orbital_mechanics)
- [Newton–Raphson method — Wikipedia](https://en.wikipedia.org/wiki/Newton%27s_method)
