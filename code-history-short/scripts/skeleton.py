"""Bones first, clothes second: a full-body figure whose joints are always right.

    python skeleton.py     # -> out/skeleton.png (drawing on the left, X-ray on the right)

Why: a cartoon face can be exaggerated, but an arm that is too long or a thumb
on the wrong side looks broken at once. So every limb is solved from fixed bone
lengths. If a hand cannot reach its target the script stops with an error
instead of stretching the arm.

All lengths are in shoulder widths (SW = distance between the two shoulder joints).
"""
import io, math, os
from PIL import Image, ImageDraw
from draw import W, H, INK, SKIN, CHEEK, NOSE, HAT, HAT_BAND, COAT, LW, background, svg, to_png

UPPER_ARM, FOREARM, HAND = .80, .63, .42          # forearm is about a fifth shorter than the upper arm
TORSO, THIGH, SHIN = 1.35, 1.20, 1.10
ANKLE = .17                                       # height of the ankle above the sole
MAX_WRIST = 60                                    # degrees a wrist may bend away from the forearm


def solve(a, b, l1, l2, bend):
    """Elbow or knee position between a and b. bend = (x, y) direction the joint should point to."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if not abs(l1 - l2) < d < l1 + l2:
        raise ValueError(f'cannot reach: distance {d:.0f}, bones {l1:.0f} + {l2:.0f}. Move the target or the body, never stretch the limb.')
    k = math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    base = math.atan2(dy, dx)
    both = [(a[0] + l1 * math.cos(base + s * k), a[1] + l1 * math.sin(base + s * k)) for s in (-1, 1)]
    return max(both, key=lambda p: (p[0] - a[0]) * bend[0] + (p[1] - a[1]) * bend[1])


def limb(points, width, col):
    """A sleeve or trouser leg: thick outline first, colour on top, so the joint has no seam."""
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in points)
    return ''.join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="{cap}"/>'
                   for c, w, cap in ((INK, width + 2 * LW, 'round'), (col, width, 'round')))


def hand(wrist, angle, size, thumb_side):
    """Four fingers held together plus a thumb. thumb_side = 1 or -1 (which side of the hand)."""
    k, s = size / 100, thumb_side
    fingers = ''.join(f'<path d="M52 {y} L96 {y * .8}" stroke-width="2.4"/>' for y in (-12, 1, 14))
    return (f'<g transform="translate({wrist[0]:.1f} {wrist[1]:.1f}) rotate({angle:.1f}) scale({k:.3f} {k * s:.3f})" '
            f'stroke="{INK}" stroke-width="{LW / k * .8:.1f}" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="M22 18 C36 44 60 50 74 42 C80 36 74 28 64 28 C52 28 46 18 44 8Z" fill="{SKIN}"/>'
            f'<path d="M-8 -20 C20 -30 60 -30 92 -22 C108 -16 108 14 92 20 C60 28 20 26 -8 20Z" fill="{SKIN}"/>{fingers}</g>')


class Figure:
    """Place shoulders, hips, hands and feet; joints are solved and checked."""

    def __init__(self, x=540, ground=1760, sw=300):
        self.sw, self.ground, self.bones = sw, ground, []
        hip = ground - (ANKLE + (THIGH + SHIN) * .993) * sw          # .993: knees almost straight, never locked
        self.hips = [(x - .30 * sw, hip), (x + .30 * sw, hip)]
        self.shoulders = [(x - .5 * sw, hip - TORSO * sw), (x + .5 * sw, hip - TORSO * sw)]
        self.x, self.neck = x, hip - TORSO * sw - .19 * sw

    def arm(self, side, wrist, hand_angle, thumb, elbow=(0, 1), col=COAT):
        """side 0 = left of the picture, 1 = right. thumb = (x, y) direction the thumb must point to."""
        s, sw = self.shoulders[side], self.sw
        e = solve(s, wrist, UPPER_ARM * sw, FOREARM * sw, elbow)
        fore = math.degrees(math.atan2(wrist[1] - e[1], wrist[0] - e[0]))
        bent = abs((fore - hand_angle + 180) % 360 - 180)
        if bent > MAX_WRIST:
            raise ValueError(f'wrist bent {bent:.0f} degrees; people manage about {MAX_WRIST}. Turn the hand or move the elbow.')
        r = math.radians(hand_angle)
        t = 1 if -math.sin(r) * thumb[0] + math.cos(r) * thumb[1] > 0 else -1
        tip = (wrist[0] + HAND * sw * math.cos(r), wrist[1] + HAND * sw * math.sin(r))
        self.bones += [(s, e), (e, wrist), (wrist, tip)]
        return hand(wrist, hand_angle, HAND * sw, t) + limb([s, e, wrist], .27 * sw, col)

    def leg(self, side, foot_x, col, boot=INK):
        hip, sw, out = self.hips[side], self.sw, -1 if side == 0 else 1
        ankle = (foot_x, self.ground - ANKLE * sw)
        knee = solve(hip, ankle, THIGH * sw, SHIN * sw, (out, 0))
        self.bones += [(hip, knee), (knee, ankle)]
        mid = ((knee[0] + ankle[0]) / 2, (knee[1] + ankle[1]) / 2)
        toe = foot_x + out * .26 * sw
        return (limb([hip, knee, ankle], .32 * sw, col) + limb([mid, ankle], .325 * sw, boot) +
                f'<path d="M{foot_x - out * .16 * sw:.1f} {self.ground} L{foot_x - out * .15 * sw:.1f} {ankle[1]:.1f} L{foot_x + out * .13 * sw:.1f} {ankle[1] - 10:.1f} '
                f'Q{toe:.1f} {ankle[1]:.1f} {toe:.1f} {self.ground} Z" fill="{boot}" stroke="{INK}" stroke-width="{LW}"/>')

    def xray(self, picture):
        """Overlay the bones: elbows should bend the right way, both arms should be equally long."""
        im = picture.copy(); d = ImageDraw.Draw(im)
        for a, b in self.bones:
            d.line([a, b], fill='#00d5ff', width=9)
        for a, b in self.bones:
            for x, y in (a, b):
                d.ellipse([x - 12, y - 12, x + 12, y + 12], fill='#ff2d55')
        return im


def soldier():
    """A saluting officer: the pose that breaks most often (elbow, wrist and thumb all matter)."""
    f = Figure(); sw, x, n = f.sw, f.x, f.neck
    (lx, sy), (rx, _) = f.shoulders
    hy = f.hips[0][1]
    trousers = '#8a7a5c'
    legs = f.leg(0, x - .36 * sw, trousers) + f.leg(1, x + .36 * sw, trousers)
    rest = f.arm(1, (rx + .30 * sw, sy + 1.33 * sw), 96, thumb=(-1, 0), elbow=(1, 0))            # hanging arm, thumb towards the body
    body = (f'<path d="M{lx - 34} {sy + 30} Q{lx - 24} {sy - 42} {lx + 30} {sy - 46} Q{x} {sy - 74} {rx - 30} {sy - 46} Q{rx + 24} {sy - 42} {rx + 34} {sy + 30} L{rx + 4} {hy - 60} L{rx + 46} {hy + 96} H{lx - 46} L{lx - 4} {hy - 60}Z" fill="{COAT}"/>'
            f'<path d="M{lx - 2} {hy - 78} H{rx + 2} V{hy - 38} H{lx - 2}Z" fill="{HAT_BAND}"/><path d="M{x} {sy - 58} V{hy - 78} M{x} {hy - 38} V{hy + 92}" fill="none"/>'
            + ''.join(f'<circle cx="{x + 26}" cy="{sy + 60 + 72 * i}" r="8" fill="#ffd98a"/>' for i in range(4)))
    k = sw / 300 * .82; hy0 = n - 86 * k                                                            # head, about a quarter larger than life
    head = (f'<g transform="translate({x} {hy0}) scale({k})"><path d="M-44 60 V150 H44 V60Z" fill="{SKIN}"/>'
            f'<path d="M-150 -90 C-160 60 -80 90 0 90 C80 90 160 60 150 -90 C150 -330 -150 -330 -150 -90 Z" fill="{SKIN}"/>'
            f'<circle cx="-92" cy="-40" r="34" fill="{CHEEK}" stroke="none"/><circle cx="92" cy="-40" r="34" fill="{CHEEK}" stroke="none"/>'
            f'<circle cx="-55" cy="-130" r="34" fill="#fff"/><circle cx="55" cy="-130" r="34" fill="#fff"/>'
            f'<circle cx="-50" cy="-126" r="11" fill="{INK}"/><circle cx="60" cy="-126" r="11" fill="{INK}"/>'
            f'<path d="M-10 -130 C-30 -40 -40 10 0 20 C40 22 40 -20 18 -130 Z" fill="{NOSE}"/>'
            f'<path d="M-95 40 C-60 15 -20 25 0 35 C20 25 60 15 95 40 C60 50 20 45 0 48 C-20 45 -60 50 -95 40Z" fill="#7a4a2e"/>'
            f'<path d="M-260 -190 C-200 -240 200 -240 260 -190 C200 -160 -200 -160 -260 -190Z" fill="{HAT}"/>'
            f'<path d="M-140 -195 C-150 -360 150 -360 140 -195 Z" fill="{HAT}"/><path d="M-142 -230 H142 V-195 H-142Z" fill="{HAT_BAND}"/></g>')
    brim = (x - 235 * k, hy0 - 170 * k)                                                             # finger tips touch the hat brim
    a = -52; r = math.radians(a); wrist = (brim[0] - HAND * sw * math.cos(r), brim[1] - HAND * sw * math.sin(r))
    salute = f.arm(0, wrist, a, thumb=(1, 0), elbow=(-1, .2))
    return f, f'<g stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round">{legs}{body}{rest}{head}{salute}</g>'


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    f, body = soldier()
    im = Image.open(io.BytesIO(to_png(svg(background() + body)))).convert('RGB')
    sheet = Image.new('RGB', (2 * W, H)); sheet.paste(im, (0, 0)); sheet.paste(f.xray(im), (W, 0))
    sheet.save('out/skeleton.png')
    print('out/skeleton.png  check: both arms equally long, thumbs towards the body, feet on the ground')
