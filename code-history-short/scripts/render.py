"""Render a short demo film timed to out/words.json.

    python voice.py && python render.py     # -> out/demo.mp4 (1080x1920, 24 fps)

Shows the basics: cut on a word, near and far layers that move differently,
a camera that settles before the joke lands, and big captions that pop two or
three words at a time. If out/mix.wav exists (python mix.py) it is used as sound.
Use it as the skeleton for your own shots.
"""
import io, json, os, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from camera import layered, path, report
from draw import INK, W, H, background, major, to_png
from script_example import LINES

FPS = 24
data = json.load(open('out/words.json'))
WORDS, END = data['words'], data['end'] + .6


def at(word, n=0):
    """Start time of the n-th occurrence of a word in the narration."""
    hits = [w['s'] for w in WORDS if w['w'].strip('.,!?').lower() == word.lower()]
    return hits[n]


def wheat(seed=3):
    """Near layer: a few stalks close to the lens. They rush past when the camera moves."""
    rng = np.random.default_rng(seed); o = ''
    for x in (-60, 40, 130, 930, 1030, 1150):
        lean, top = rng.uniform(-40, 40), rng.uniform(1180, 1420)
        o += f'<path d="M{x} 2300 Q{x} {top + 300:.0f} {x + lean:.0f} {top:.0f}" fill="none" stroke="{INK}" stroke-width="15"/>'
        o += f'<path d="M{x} 2300 Q{x} {top + 300:.0f} {x + lean:.0f} {top:.0f}" fill="none" stroke="#e8b84a" stroke-width="8"/>'
        o += ''.join(f'<ellipse cx="{x + lean + s * 17:.0f}" cy="{top + 28 * k:.0f}" rx="13" ry="22" transform="rotate({s * 24} {x + lean + s * 17:.0f} {top + 28 * k:.0f})" '
                     f'fill="#f3cf6b" stroke="{INK}" stroke-width="3.5"/>' for k in range(6) for s in (-1, 1))
    return o


B1, TWO = at('birds', 1), at('Two')

# Shot list: (start, when the joke lands, why the camera does this, camera, how much he smiles).
# Every shot starts on a word. Write the reason first; if there is none, drop the move.
SHOTS = [
    (0.0, None, 'peek at him from inside the wheat, then rise: he looks like a hero',
     lambda t: path(t, [(0, (430, 1180, .92, 0)), (2.6, (540, 1000, 1.12, 0))]), .3),
    (B1, B1 + .35, 'crash zoom to the face: the punchline is that he has no answer',
     lambda t: path(t, [(B1, (540, 1020, 1.15, 0)), (B1 + .3, (540, 1230, 2.0, -4)), (END, (540, 1230, 2.1, -4))]), 0),
    (TWO, None, 'wide and level again: back in his own world, everything in order',
     lambda t: path(t, [(TWO, (640, 1040, .88, 0)), (TWO + 1.6, (540, 980, 1.0, 0)), (END, (540, 980, 1.05, 0))]), 1),
]
SKY, WHEAT = background(), wheat()


def picture(t):
    """The drawing at time t: sky far away, the major in the middle, wheat near the lens."""
    _, _, _, cam, grin = [s for s in SHOTS if s[0] <= t][-1]
    return layered([(2.5, SKY), (1.0, major(grin=grin)), (.55, WHEAT)], cam(t))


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
    img = Image.open(io.BytesIO(to_png(picture(t)))).convert('RGB')
    live = [c for c in CAPS if c[0] <= t < c[1]]
    if live:                                             # newest caption wins; yellow, low on screen, clear of faces
        s, e, text = live[-1]
        pop = 1 + .12 * max(0, 1 - (t - s) / .12)
        ImageDraw.Draw(img).text((W / 2, H * .80), text, font=font(int(92 * pop)), fill='#ffd43b', anchor='mm',
                                 stroke_width=8, stroke_fill='#1d1b2e')
    return img


def main():
    report([s[:4] for s in SHOTS], END)                                 # read this before spending time on rendering
    sound = 'out/mix.wav' if os.path.exists('out/mix.wav') and os.path.getmtime('out/mix.wav') >= os.path.getmtime('out/voice.wav') else 'out/voice.wav'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', sound, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                           '-af', 'apad', '-c:a', 'aac', '-b:a', '192k', '-t', f'{END:.2f}', 'out/demo.mp4'], stdin=subprocess.PIPE)
    n = int(END * FPS)
    with ProcessPoolExecutor() as pool:                   # draw several pictures at once
        for i, raw in enumerate(pool.map(pixels, range(n), chunksize=4)):
            ff.stdin.write(raw)
            if i % FPS == 0:
                print(f'\r{i / FPS:.0f}/{END:.0f} s', end='', flush=True)
    ff.stdin.close(); ff.wait()
    print(f'\nout/demo.mp4  (sound: {sound})')


def pixels(i):
    return np.asarray(frame(i / FPS)).tobytes()


if __name__ == '__main__':
    main()
