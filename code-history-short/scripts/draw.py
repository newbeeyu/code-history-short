"""Flat-ink drawing kit: one character and one background, written as SVG.

Style rules baked in: even line width, big flat colour blocks, no gradients
or blur on characters, no light on faces, eyes are two big white circles,
long red nose, hair and stubble built from short strokes.

    python draw.py        # writes out/character.png so you can check the look
"""
import os
import numpy as np
import resvg_py

W, H = 1080, 1920
INK = '#1d1b2e'
SKIN, CHEEK, NOSE = '#f2a493', '#e5707a', '#e0525f'
HAT, HAT_BAND, COAT = '#d8b062', '#7a3b2e', '#5fa04e'
SKY_TOP, SKY_BOT, GROUND = '#9fb4ee', '#f4a0b4', '#f3b57d'
LW = 4.4


def strokes(rng, cx, cy, rx, ry, n, length, col=INK, w=2.6, angle=-90, spread=35):
    """Short hair/stubble strokes inside an ellipse. Pass a fixed rng so frames do not flicker."""
    out = []
    for _ in range(n):
        a, r = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 1))
        x, y = cx + r * rx * np.cos(a), cy + r * ry * np.sin(a)
        t = np.radians(angle + rng.uniform(-spread, spread))
        L = length * rng.uniform(.6, 1.2)
        out.append(f'<path d="M{x:.1f} {y:.1f} l{L * np.cos(t):.1f} {L * np.sin(t):.1f}" '
                   f'stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    return ''.join(out)


def background():
    """Sky, sun rays and a flat field. The sky gradient is the only gradient allowed."""
    rays = ''.join(f'<path d="M540 1180 L{540 + 2400 * np.cos(np.radians(a)):.0f} {1180 + 2400 * np.sin(np.radians(a)):.0f} '
                   f'L{540 + 2400 * np.cos(np.radians(a + 7)):.0f} {1180 + 2400 * np.sin(np.radians(a + 7)):.0f}Z" fill="#fff" opacity=".13"/>'
                   for a in range(180, 360, 14))
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{SKY_TOP}"/><stop offset="1" stop-color="{SKY_BOT}"/></linearGradient></defs>'
            f'<rect x="-600" y="-600" width="{W + 1200}" height="{H + 1200}" fill="url(#sky)"/>{rays}'
            f'<rect x="-600" y="1180" width="{W + 1200}" height="1400" fill="{GROUND}"/>'
            f'<path d="M-600 1180 H{W + 600}" stroke="{INK}" stroke-width="{LW}"/>')


def major(x=540, y=1300, s=1.6, grin=0.0, seed=7):
    """Half-body officer: hat, big nose, moustache. grin 0..1 opens the smile."""
    rng = np.random.default_rng(seed)
    o = f'<g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round">'
    o += f'<path d="M-360 900 L-330 420 C-310 120 -170 40 0 40 C170 40 310 120 330 420 L360 900 Z" fill="{COAT}"/>'          # body
    o += f'<path d="M-60 40 L0 170 L60 40 Z" fill="#f4efe2"/><path d="M-14 60 L0 170 L14 60 Z" fill="{INK}"/>'  # collar, tie
    o += f'<path d="M-150 -90 C-160 60 -80 90 0 90 C80 90 160 60 150 -90 C150 -330 -150 -330 -150 -90 Z" fill="{SKIN}"/>'  # head
    o += f'<ellipse cx="-155" cy="-110" rx="32" ry="48" fill="{SKIN}"/><ellipse cx="155" cy="-110" rx="32" ry="48" fill="{SKIN}"/>'
    o += f'<circle cx="-92" cy="-40" r="34" fill="{CHEEK}" stroke="none"/><circle cx="92" cy="-40" r="34" fill="{CHEEK}" stroke="none"/>'
    o += f'<circle cx="-55" cy="-130" r="34" fill="#fff"/><circle cx="55" cy="-130" r="34" fill="#fff"/>'   # eyes
    o += f'<circle cx="-48" cy="-126" r="11" fill="{INK}"/><circle cx="62" cy="-126" r="11" fill="{INK}"/>'
    o += f'<path d="M-10 -130 C-30 -40 -40 10 0 20 C40 22 40 -20 18 -130 Z" fill="{NOSE}"/>'               # nose
    mouth = 18 + 40 * grin
    o += f'<path d="M-70 45 Q0 {45 + mouth} 70 45 Z" fill="#fff"/>'                                          # smile
    o += f'<path d="M-95 30 C-60 5 -20 15 0 25 C20 15 60 5 95 30 C60 40 20 35 0 38 C-20 35 -60 40 -95 30Z" fill="#7a4a2e"/>'
    o += strokes(rng, 0, 60, 120, 40, 70, 9, col='#5a3a2a', w=2.2, angle=90, spread=60)                     # stubble
    o += f'<path d="M-260 -210 C-200 -260 200 -260 260 -210 C200 -180 -200 -180 -260 -210Z" fill="{HAT}"/>'   # brim
    o += f'<path d="M-140 -215 C-150 -380 150 -380 140 -215 Z" fill="{HAT}"/><path d="M-142 -250 H142 V-215 H-142Z" fill="{HAT_BAND}"/>'
    return o + '</g>'


def svg(body, cam=(540, 960, 1.0, 0.0)):
    """Wrap a drawing with a camera: (centre x, centre y, zoom, roll in degrees)."""
    cx, cy, z, r = cam
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<g transform="translate({W / 2} {H / 2}) rotate({r}) scale({z}) translate({-cx} {-cy})">{body}</g></svg>')


def to_png(svg_text):
    return bytes(resvg_py.svg_to_bytes(svg_string=svg_text))


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    open('out/character.png', 'wb').write(to_png(svg(background() + major(grin=.6))))
    print('out/character.png')
