"""Render a short demo film timed to out/words.json.

    python voice.py && python render.py     # -> out/demo.mp4 (1080x1920, 24 fps)

Shows the three basic moves: cut on a word, camera move that settles and
holds, and big captions that pop two or three words at a time.
Use it as the skeleton for your own shots.
"""
import io, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from draw import W, H, background, major, svg, to_png
from script_example import LINES

FPS = 24
data = json.load(open('out/words.json'))
WORDS, END = data['words'], data['end'] + .6


def at(word, n=0):
    """Start time of the n-th occurrence of a word in the narration."""
    hits = [w['s'] for w in WORDS if w['w'].strip('.,!?').lower() == word.lower()]
    return hits[n]


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def move(t, t0, t1, a, b):
    """Camera from a to b between t0 and t1, then hold still (gives the joke time)."""
    u = ease((t - t0) / (t1 - t0))
    return tuple(p + (q - p) * u for p, q in zip(a, b))


# Shot list: each shot starts on a word and says why the camera moves.
SHOTS = [
    (0.0,           'slow push in: we meet the proud major',
     lambda t: svg(background() + major(grin=.3), move(t, 0, 2.5, (540, 1000, 1.0, 0), (540, 1020, 1.15, 0)))),
    (at('birds', 1), 'crash zoom to the face: the punchline',
     lambda t: svg(background() + major(grin=0), move(t, at('birds', 1), at('birds', 1) + .35, (540, 1020, 1.15, 0), (540, 1230, 2.0, -4)))),
    (at('Two'),     'wide and level again: back to his plan',
     lambda t: svg(background() + major(grin=1), move(t, at('Two'), at('Two') + 1.2, (540, 1000, .9, 0), (540, 980, 1.0, 0)))),
]


def plain(x):
    return ''.join(c for c in x.lower() if c.isalnum())


def captions():
    """Pop up to three words at a time; never run across a sentence end.
    Text comes from the script (edge-tts drops punctuation), timing from words.json."""
    out = []
    for lid, text, *_ in LINES:
        toks, cur = text.split(), []
        for w in (w for w in WORDS if w['line'] == lid):
            take = []                                   # one spoken word can be several script tokens ("In 1932,")
            while toks and plain(''.join(take)) != plain(w['w']):
                take.append(toks.pop(0))
            cur.append((' '.join(take) or w['w'], w))
            if len(cur) == 3 or cur[-1][0][-1] in '.,!?':
                out.append((cur[0][1]['s'], cur[-1][1]['e'] + .15, ' '.join(t for t, _ in cur))); cur = []
        if cur:
            out.append((cur[0][1]['s'], cur[-1][1]['e'] + .15, ' '.join(t for t, _ in cur)))
    return out


def font(size):
    for f in ['/System/Library/Fonts/Supplemental/Futura.ttc', '/System/Library/Fonts/Supplemental/Arial Black.ttf',
              'C:/Windows/Fonts/ariblk.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


CAPS = captions()


def frame(t):
    shot = [s for s in SHOTS if s[0] <= t][-1]
    img = Image.open(io.BytesIO(to_png(shot[2](t)))).convert('RGB')
    live = [c for c in CAPS if c[0] <= t < c[1]]
    if live:                                             # newest caption wins; yellow, low on screen, clear of faces
        s, e, text = live[-1]
        pop = 1 + .12 * max(0, 1 - (t - s) / .12)
        ImageDraw.Draw(img).text((W / 2, H * .80), text, font=font(int(92 * pop)), fill='#ffd43b', anchor='mm',
                                 stroke_width=8, stroke_fill='#1d1b2e')
    return img


ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-i', 'out/voice.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                       '-af', 'apad', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', 'out/demo.mp4'], stdin=subprocess.PIPE)
n = int(END * FPS)
for i in range(n):
    ff.stdin.write(np.asarray(frame(i / FPS)).tobytes())
    if i % FPS == 0:
        print(f'\r{i / FPS:.0f}/{END:.0f} s', end='', flush=True)
ff.stdin.close(); ff.wait()
print('\nout/demo.mp4')
for s in SHOTS:
    print(f'  {s[0]:5.2f}s  {s[1]}')
