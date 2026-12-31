"""Measure a tune you want to cut to: beats, loud and quiet passages, sharp hits, last note.

    python beat.py music.mp3            # prints the map
    python beat.py music.mp3 180 195    # lists every hit between two times

Claude cannot hear. These numbers are how it finds where a phrase starts, where
the band gets quiet, and where the final note is. Your ears decide if it is good.
"""
import subprocess, sys
import numpy as np

SR, HOP, N = 22050, 256, 2048


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def onset(x):
    """How much new sound starts at each moment."""
    win = np.hanning(N)
    S = np.abs(np.stack([np.fft.rfft(x[i:i + N] * win) for i in range(0, len(x) - N, HOP)]))
    L = np.log1p(40 * S / np.percentile(S, 99))
    d = np.r_[0, 0, np.maximum(0, L[2:] - L[:-2]).sum(1)]
    k = np.hanning(87)
    d = np.maximum(0, d - np.convolve(d, k / k.sum(), 'same'))
    return d / (d.std() + 1e-9)


def beats(o, low=70, high=190):
    """Beat times. Real players speed up and slow down, so each beat is found, not assumed."""
    fps = SR / HOP
    ac = np.correlate(o, o, 'full')[len(o):]
    bpm = 60 * fps / np.arange(1, len(ac) + 1)
    ok = (bpm > low) & (bpm < high)
    period = np.arange(1, len(ac) + 1)[ok][np.argmax((ac * np.exp(-.5 * (np.log2(bpm / 115) / .7) ** 2))[ok])]
    back = np.arange(-int(1.4 * period), -int(.7 * period))
    cost = -100 * np.log(-back / period) ** 2
    score, prev = o.copy(), -np.ones(len(o), int)
    for i in range(int(1.4 * period), len(o)):
        s = score[i + back] + cost
        j = s.argmax(); score[i] += s[j]; prev[i] = i + back[j]
    i, out = len(o) - period + score[-period:].argmax(), []
    while i >= 0:
        out.append(i); i = prev[i]
    return (np.array(out[::-1]) * HOP + N / 2) / SR, 60 * fps / period


def level(x, a, b):
    y = x[int(a * SR):int(b * SR)]
    return 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-6) if len(y) else -120


def hits(x, a, b):
    """Moments where the sound jumps up within 30 ms: note starts you can put a cut or a stamp on."""
    k = SR // 100
    y = x[int(a * SR):int(b * SR)]; y = y[:len(y) // k * k].reshape(-1, k)
    e = 20 * np.log10(np.sqrt((y ** 2).mean(1)) + 1e-5)
    d = e[3:] - e[:-3]
    return [(a + (i + 2) * .01, d[i]) for i in range(1, len(d) - 1) if d[i] > 5 and d[i] >= d[i - 1] and d[i] > d[i + 1]]


if __name__ == '__main__':
    x = load(sys.argv[1])
    if len(sys.argv) > 3:
        for t, d in hits(x, float(sys.argv[2]), float(sys.argv[3])):
            print(f'{t:7.2f}s  +{d:.0f} dB')
        sys.exit()
    b, bpm = beats(onset(x))
    print(f'{len(x) / SR:.1f} s, about {bpm:.0f} beats per minute, {len(b)} beats')
    loud = np.median([level(x, p, q) for p, q in zip(b[:-1], b[1:])])
    for i in range(0, len(b) - 8, 8):
        v = level(x, b[i], b[i + 8]) - loud
        print(f'{b[i]:7.2f}s  beat {i:3d}  {v:+5.1f} dB  ' + '#' * int(np.clip(20 + v * 1.4, 0, 40)))
    sound = [t for t in np.arange(0, len(x) / SR - .05, .05) if level(x, t, t + .05) > loud - 14]
    end = sound[-1]
    print('last loud notes:', ', '.join(f'{t:.2f}s' for t, _ in hits(x, max(0, end - 2), min(len(x) / SR, end + .3))[-3:]))
