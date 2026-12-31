"""Camera moves with depth, plus a check that the shot list is not monotonous.

A camera is (x, y, zoom, roll): the point of the picture it looks at, how close
it is, and the tilt in degrees.

    layered([(3.0, sky), (1.0, person), (.6, wheat)], cam)

Depth 1 is the plane of the person. Far things (3.0) drift slowly, near things
(.6) rush past: that difference is what makes a flat drawing feel deep.
"""
import math
from draw import W, H


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def path(t, keys):
    """Camera at time t from [(time, cam), ...]. It eases into every key and holds after the last one."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            return tuple(p + (q - p) * u for p, q in zip(a, b))
    return keys[-1][1]


def layered(layers, cam, rest=(540, 960)):
    """layers = [(depth, svg text), ...] from far to near. Returns one SVG document."""
    cx, cy, zoom, roll = cam
    out = ''
    for depth, body in layers:
        z = 1 + (zoom - 1) / depth
        x, y = rest[0] + (cx - rest[0]) / depth, rest[1] + (cy - rest[1]) / depth
        out += f'<g transform="scale({z:.4f}) translate({-x:.2f} {-y:.2f})">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<g transform="translate({W / 2} {H / 2}) rotate({roll:.3f})">{out}</g></svg>')


def travel(cams):
    """How far the picture moves over a list of cameras, in pixels."""
    d = 0
    for a, b in zip(cams, cams[1:]):
        d += math.hypot(b[0] - a[0], b[1] - a[1]) * b[2] + abs(math.log(b[2] / a[2])) * 1100 + abs(b[3] - a[3]) * 20
    return d


SIZES = [(1.05, 'wide'), (1.5, 'medium'), (99, 'close')]


def report(shots, end):
    """shots = [(start, joke time or None, reason, camera function)]. Prints one line per shot and warns about dull lists."""
    rows = []
    for i, (t0, joke, why, cam) in enumerate(shots):
        t1 = shots[i + 1][0] if i + 1 < len(shots) else end
        cams = [cam(t0 + (t1 - t0) * k / 40) for k in range(41)]
        size = next(n for z, n in SIZES if cams[-1][2] <= z)
        rows.append((t0, t1, size, travel(cams)))
        print(f'  {i + 1:2d}  {t0:5.2f}-{t1:5.2f}s  {size:6s}  moves {rows[-1][3]:4.0f} px  joke {"-" if joke is None else f"{joke:.2f}s"}  {why}')
        if joke is not None and travel([cam(joke + k * .05) for k in range(7)]) > 160:
            print('      ! the camera is still rushing when the joke lands: let it settle first')
    if any(a[2] == b[2] == c[2] for a, b, c in zip(rows, rows[1:], rows[2:])):
        print('  ! three shots in a row are framed the same size')
    if sum(r[3] < 40 for r in rows) > len(rows) / 3:
        print('  ! more than a third of the shots hardly move')
