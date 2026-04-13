# -*- coding: utf-8 -*-
"""
Solar System Orbital Simulation
=================================
Plots all 8 planets orbiting the Sun using Kepler's equation with real
orbital elements at J2000.0 (January 1.5, 2000).

Physics:
  - Kepler's equation (M = E - e·sin E) solved by Newton-Raphson
  - Each planet: heliocentric ellipse, Sun at one focus
  - Orbits oriented in the ecliptic plane by the longitude of perihelion (ω̃)
  - Inclinations omitted (2D ecliptic projection)

Eccentricity note:
  Real eccentricities (e.g. Venus 0.007, Earth 0.017) are so small the orbits
  look indistinguishable from circles at any plot scale. A larger *visual*
  eccentricity (e_vis) is used for both orbit shape AND motion so the planet
  always sits on the guide ellipse. Relative ordering is preserved:
  Mercury > Mars > Saturn > Jupiter > Uranus > Earth > Venus > Neptune.
  True values are shown in the HUD distance readouts.

Layout:
  - Main axes: full solar system (all 8 planets, ~32 AU scale)
  - Inset axes: inner solar system (Mercury–Mars, 2 AU scale)
  - HUD: current date, year counter, Earth/Mars/Jupiter distances
"""

import datetime
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation

# ---------------------------------------------------------------------------
# Kepler solver
# ---------------------------------------------------------------------------
def solve_kepler(M, ecc, tol=1e-10):
    """Newton-Raphson iteration: find eccentric anomaly E for mean anomaly M."""
    E = M.copy()
    for _ in range(50):
        dE = (M - E + ecc * np.sin(E)) / (1 - ecc * np.cos(E))
        E += dE
        if np.max(np.abs(dE)) < tol:
            break
    return E

# ---------------------------------------------------------------------------
# Orbital elements at J2000.0
# (name, a[AU], e_real, e_vis, T[days], ω̃[deg], M0[deg], color, markersize,
#  trail_main[frames], trail_inner[frames or None])
#
# e_vis: exaggerated eccentricity used for orbit shape and motion
# e_real: true eccentricity used only for distance readouts in HUD
# Relative ordering of e_vis matches real ordering.
# ---------------------------------------------------------------------------
PLANET_SPECS = [
    ('Mercury', 0.38710, 0.20563, 0.50,  87.969,  77.456, 174.795, '#aaaaaa',  5,  6, 40),
    ('Venus',   0.72333, 0.00677, 0.12, 224.701, 131.564,  50.416, '#ffdd88',  7,  6, 25),
    ('Earth',   1.00000, 0.01671, 0.12, 365.256, 102.937, 357.527, '#3399ff',  7,  6, 20),
    ('Mars',    1.52366, 0.09341, 0.20, 686.971, 336.060,  19.373, '#ff4422',  6,  8, 16),
    ('Jupiter', 5.20336, 0.04839, 0.30, 4332.589, 14.331,  20.066, '#ffaa66', 13, 12, None),
    ('Saturn',  9.53707, 0.05415, 0.28, 10759.22, 93.057, 316.980, '#ddcc88', 11,  9, None),
    ('Uranus',  19.1913, 0.04717, 0.28, 30685.40, 173.005, 141.050, '#66ddee',  9,  6, None),
    ('Neptune', 30.0690, 0.00859, 0.15, 60189.00,  48.124, 256.726, '#4466ff',  9,  5, None),
]

INNER_NAMES = {'Mercury', 'Venus', 'Earth', 'Mars'}

# ---------------------------------------------------------------------------
# Simulation parameters
# ---------------------------------------------------------------------------
START_DATE     = datetime.date(2000, 1, 1)   # J2000.0
TOTAL_YEARS    = 10
DAYS_PER_FRAME = 3
N_STEPS        = int(TOTAL_YEARS * 365.25)   # ≈ 3653
FRAMES         = N_STEPS // DAYS_PER_FRAME   # ≈ 730
INTERVAL_MS    = 30

t_arr     = np.linspace(0, TOTAL_YEARS * 365.25, N_STEPS, endpoint=False)
frame_idx = np.linspace(0, N_STEPS - 1, FRAMES, dtype=int)

# ---------------------------------------------------------------------------
# Precompute positions for all planets
# ---------------------------------------------------------------------------
planets = []
for name, a, e_real, e_vis, T, om_deg, M0_deg, color, ms, trail_m, trail_i in PLANET_SPECS:
    b_vis  = a * np.sqrt(1 - e_vis**2)   # semi-minor (visual)
    N_orb  = 2 * np.pi / T
    om     = np.radians(om_deg)
    M0     = np.radians(M0_deg)
    cos_om, sin_om = np.cos(om), np.sin(om)

    # Use visual eccentricity for both shape and motion
    M_arr = (N_orb * t_arr + M0) % (2 * np.pi)
    E_arr = solve_kepler(M_arr, e_vis)

    xp = a * (np.cos(E_arr) - e_vis)
    yp = b_vis * np.sin(E_arr)
    x_arr = xp * cos_om - yp * sin_om
    y_arr = xp * sin_om + yp * cos_om

    # True distance: separate Kepler solve with real eccentricity
    E_real_arr = solve_kepler(M_arr, e_real)
    r_arr      = a * (1 - e_real * np.cos(E_real_arr))

    planets.append({
        'name': name, 'a': a, 'e_real': e_real, 'e_vis': e_vis, 'T': T,
        'color': color, 'ms': ms,
        'trail_m': trail_m, 'trail_i': trail_i,
        'x': x_arr, 'y': y_arr, 'r': r_arr,
        'om': om, 'b_vis': b_vis,
        'inner': name in INNER_NAMES,
    })

p_earth   = next(p for p in planets if p['name'] == 'Earth')
p_mars    = next(p for p in planets if p['name'] == 'Mars')
p_jupiter = next(p for p in planets if p['name'] == 'Jupiter')

# ---------------------------------------------------------------------------
# Figure
# ---------------------------------------------------------------------------
fig = plt.figure(figsize=(11, 10), facecolor='#0d0d1a')
ax  = fig.add_subplot(111, aspect='equal', facecolor='#0d0d1a')

LIM = 32.5
ax.set_xlim(-LIM, LIM)
ax.set_ylim(-LIM, LIM)
ax.set_xlabel('x [AU]', color='#aaaacc', fontsize=9)
ax.set_ylabel('y [AU]', color='#aaaacc', fontsize=9)
ax.set_title('Solar System Orbital Simulation  (J2000.0)',
             color='white', fontsize=13, pad=10)
ax.tick_params(colors='#aaaacc', labelsize=8)
for sp in ax.spines.values():
    sp.set_edgecolor('#333355')
ax.grid(color='#1a1a33', linewidth=0.5, zorder=0)

ax.text(0.50, 0.01,
        'Eccentricities exaggerated for visibility — relative ordering preserved  '
        '(true values in HUD)',
        transform=ax.transAxes, fontsize=7, color='#888899',
        ha='center', va='bottom', style='italic')

# ---------------------------------------------------------------------------
# Inner solar system inset
# ---------------------------------------------------------------------------
INNER_LIM = 2.0
ax_in = ax.inset_axes([0.03, 0.56, 0.38, 0.42])
ax_in.set_aspect('equal')
ax_in.set_xlim(-INNER_LIM, INNER_LIM)
ax_in.set_ylim(-INNER_LIM, INNER_LIM)
ax_in.set_facecolor('#09091a')
ax_in.tick_params(colors='#444466', labelsize=6)
for sp in ax_in.spines.values():
    sp.set_edgecolor('#333355')
ax_in.grid(color='#111133', linewidth=0.4, zorder=0)
ax_in.set_title('Inner Solar System', color='#aaaacc', fontsize=8, pad=4)

# ---------------------------------------------------------------------------
# Static elements
# ---------------------------------------------------------------------------
_th = np.linspace(0, 2 * np.pi, 500)

for pd in planets:
    a, e_vis, om, b_vis = pd['a'], pd['e_vis'], pd['om'], pd['b_vis']
    cos_om, sin_om = np.cos(om), np.sin(om)
    xp_g = a * np.cos(_th) - a * e_vis
    yp_g = b_vis * np.sin(_th)
    x_g  = xp_g * cos_om - yp_g * sin_om
    y_g  = xp_g * sin_om + yp_g * cos_om
    ax.plot(x_g, y_g, '--', color=pd['color'], lw=0.5, alpha=0.22, zorder=1)
    if pd['inner']:
        ax_in.plot(x_g, y_g, '--', color=pd['color'], lw=0.8, alpha=0.35, zorder=1)

# Sun — main axes
ax.add_patch(plt.Circle((0, 0), 1.4,  color='#FF8C00', alpha=0.12, zorder=4))
ax.add_patch(plt.Circle((0, 0), 0.8,  color='#FF8C00', alpha=0.22, zorder=4))
ax.add_patch(plt.Circle((0, 0), 0.38, color='#FFD700',             zorder=5))
ax.plot(0, 0, '+', color='white', markersize=5, zorder=6)

# Sun — inset
ax_in.add_patch(plt.Circle((0, 0), 0.07, color='#FF8C00', alpha=0.35, zorder=4))
ax_in.add_patch(plt.Circle((0, 0), 0.04, color='#FFD700',            zorder=5))

# Outer planet name labels — at E=π/2 in perifocal frame, pushed slightly outward
for pd in [p for p in planets if not p['inner']]:
    a, e_vis, om, b_vis = pd['a'], pd['e_vis'], pd['om'], pd['b_vis']
    cos_om, sin_om = np.cos(om), np.sin(om)
    xp_l = -a * e_vis          # x at E=π/2 in perifocal frame
    yp_l = b_vis               # y at E=π/2
    x_l  = xp_l * cos_om - yp_l * sin_om
    y_l  = xp_l * sin_om + yp_l * cos_om
    r_l  = np.hypot(x_l, y_l)
    x_l += x_l / r_l * a * 0.06
    y_l += y_l / r_l * a * 0.06
    ax.text(x_l, y_l, pd['name'], color=pd['color'],
            fontsize=7.5, ha='center', va='bottom', alpha=0.85, zorder=6)

# ---------------------------------------------------------------------------
# Dynamic elements
# ---------------------------------------------------------------------------
for pd in planets:
    tl, = ax.plot([], [], '-', color=pd['color'], lw=1.0, alpha=0.55, zorder=8)
    dt, = ax.plot([], [], 'o', color=pd['color'], markersize=pd['ms'],
                   markeredgecolor='white', markeredgewidth=0.4, zorder=10)
    pd['tl'] = tl
    pd['dt'] = dt

for pd in [p for p in planets if p['inner']]:
    ti, = ax_in.plot([], [], '-', color=pd['color'], lw=1.2, alpha=0.65, zorder=8)
    di, = ax_in.plot([], [], 'o', color=pd['color'], markersize=pd['ms'] + 2,
                      markeredgecolor='white', markeredgewidth=0.5, zorder=10)
    lb  = ax_in.text(0, 0, pd['name'], color=pd['color'],
                     fontsize=7, ha='left', va='bottom', zorder=11)
    pd['ti'] = ti
    pd['di'] = di
    pd['lb'] = lb

# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------
date_text  = ax.text(0.715, 0.97, '', transform=ax.transAxes, fontsize=9,
                     color='white',   va='top', fontfamily='monospace')
year_text  = ax.text(0.715, 0.91, '', transform=ax.transAxes, fontsize=9,
                     color='#cc88ff', va='top', fontfamily='monospace')
earth_text = ax.text(0.715, 0.85, '', transform=ax.transAxes, fontsize=9,
                     color='#3399ff', va='top', fontfamily='monospace')
mars_text  = ax.text(0.715, 0.79, '', transform=ax.transAxes, fontsize=9,
                     color='#ff4422', va='top', fontfamily='monospace')
jup_text   = ax.text(0.715, 0.73, '', transform=ax.transAxes, fontsize=9,
                     color='#ffaa66', va='top', fontfamily='monospace')

# Info box with true vs visual eccentricities
ecc_lines = '\n'.join(
    f"  {pd['name']:<8} e={pd['e_real']:.4f}  vis={pd['e_vis']:.2f}"
    for pd in planets
)
ax.text(0.715, 0.995,
        f"Orbital elements (J2000.0)\n{ecc_lines}",
        transform=ax.transAxes, fontsize=6.5, color='#ccccdd',
        va='top', ha='left', fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#11112a',
                  edgecolor='#333366', alpha=0.85))

# Legend
handles = [mpatches.Patch(color='#FFD700', label='Sun')]
handles += [mpatches.Patch(color=pd['color'], label=pd['name']) for pd in planets]
ax.legend(handles=handles, loc='lower right', fontsize=7.5,
          facecolor='#11112a', edgecolor='#333366',
          labelcolor='white', framealpha=0.85)

# ---------------------------------------------------------------------------
# Animation init
# ---------------------------------------------------------------------------
def init():
    for pd in planets:
        pd['tl'].set_data([], [])
        pd['dt'].set_data([], [])
        if pd['inner']:
            pd['ti'].set_data([], [])
            pd['di'].set_data([], [])
            pd['lb'].set_position((0, 0))
    for txt in (date_text, year_text, earth_text, mars_text, jup_text):
        txt.set_text('')
    return (
        [pd['tl'] for pd in planets] +
        [pd['dt'] for pd in planets] +
        [date_text, year_text, earth_text, mars_text, jup_text]
    )

# ---------------------------------------------------------------------------
# Animation update
# ---------------------------------------------------------------------------
def update(frame):
    i      = frame_idx[frame]
    t_days = t_arr[i]

    for pd in planets:
        f0 = max(0, frame - pd['trail_m'])
        ti = frame_idx[f0: frame + 1]
        pd['tl'].set_data(pd['x'][ti], pd['y'][ti])
        pd['dt'].set_data([pd['x'][i]], [pd['y'][i]])

        if pd['inner']:
            f0i  = max(0, frame - pd['trail_i'])
            ti_i = frame_idx[f0i: frame + 1]
            pd['ti'].set_data(pd['x'][ti_i], pd['y'][ti_i])
            xn, yn = pd['x'][i], pd['y'][i]
            pd['di'].set_data([xn], [yn])
            pd['lb'].set_position((xn + 0.06, yn + 0.06))

    current_date = START_DATE + datetime.timedelta(days=t_days)
    date_text.set_text(f"Date  : {current_date.strftime('%b %d, %Y')}")
    year_text.set_text(f"Year  : {t_days / 365.25:.2f}")
    earth_text.set_text(f"r\u2295    : {p_earth['r'][i]:.4f} AU  (true)")
    mars_text.set_text( f"r\u2642    : {p_mars['r'][i]:.4f} AU  (true)")
    jup_text.set_text(  f"r\u2643    : {p_jupiter['r'][i]:.3f} AU  (true)")

    return (
        [pd['tl'] for pd in planets] +
        [pd['dt'] for pd in planets] +
        [date_text, year_text, earth_text, mars_text, jup_text]
    )

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
anim = FuncAnimation(
    fig, update,
    init_func=init,
    frames=FRAMES,
    interval=INTERVAL_MS,
    blit=False,
    repeat=True,
)

plt.tight_layout()
# anim.save('solar-system-orbits.gif', writer='pillow', fps=15, dpi=80)
# plt.savefig('solar-system-orbits.png', dpi=150, bbox_inches='tight',
#             facecolor=fig.get_facecolor())
plt.show()
