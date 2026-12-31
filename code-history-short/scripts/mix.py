"""Voice + effects + music -> out/mix.wav. render.py uses it automatically.

    python voice.py && python mix.py && python render.py

What it does for you: music steps back while someone is talking, does not pump
up in half-second breaths, ends with a little room sound where it is cut, and
the whole film is brought to -14 LUFS. Then it prints how clear the voice is.
"""
import json, re, subprocess, wave
import numpy as np
from sound_example import MUSIC, CUES, EFFECTS

SR = 48000
UNDER, OPEN = -34, -27            # music level while talking / in the gaps (voice sits at -17)
BREATH = .65                      # gaps shorter than this stay quiet


def db(x):
    return 10 ** (x / 20)


def rms(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6) if len(x) else -120


def load(path, extra='anull'):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', extra, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def loudness(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1])


def save(path, x):
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def add(track, x, t):
    i = int(round(t * SR)); x = x[max(0, -i):]; i = max(0, i)
    n = min(len(x), len(track) - i)
    if n > 0:
        track[i:i + n] += x[:n]


def cut(tune, start, length, gain, rng):
    """One piece of the tune with soft edges and a short room tail."""
    x = tune[int(start * SR):int((start + length) * SR)].copy()
    if len(x) < length * SR * .98:
        raise ValueError(f'the tune ends before {start + length:.1f}s')
    x *= db(-20 + gain) / np.sqrt((x ** 2).mean())
    a, b, n = int(.015 * SR), int(.03 * SR), int(.35 * SR)
    x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]
    room = rng.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    room = np.stack([np.convolve(room[:, c], np.ones(12) / 12, 'same') for c in (0, 1)], 1)
    room /= np.sqrt((room ** 2).sum(0))
    last = x[-n:]; size = 2 ** int(np.ceil(np.log2(2 * n)))
    tail = np.fft.irfft(np.fft.rfft(last, size, 0) * np.fft.rfft(room, size, 0), size, 0)[len(last):len(last) + n] * .35
    return np.concatenate([x, tail])


def talking(words, ms):
    """True for every millisecond someone is speaking, opened 0.1 s early, short breaths bridged."""
    on = np.zeros(ms, bool); last = -9
    for w in words:
        s = last if w['s'] - last < BREATH else w['s'] - .1
        on[max(0, int(s * 1000)):int(w['e'] * 1000) + 80] = True; last = w['e']
    return on


def follow(target, down=.05, up=.22):
    """Turn a stepped level into a smooth one: quick to step back, slow to return."""
    out = np.empty(len(target)); v = target[0]
    kd, ku = 1 - np.exp(-.001 / down), 1 - np.exp(-.001 / up)
    for i, c in enumerate(target):
        v += (c - v) * (kd if c < v else ku); out[i] = v
    return out


def main():
    data = json.load(open('out/words.json')); length = int((data['end'] + .6) * SR); rng = np.random.default_rng(1)
    voice = np.zeros((length, 2)); add(voice, load('out/voice.wav'), 0)
    spoken = np.abs(voice[:, 0]) > .02; voice *= db(-17) / np.sqrt((voice[spoken] ** 2).mean())
    effects, music = np.zeros((length, 2)), np.zeros((length, 2))
    for path, t, level in EFFECTS:
        x = load(path); x *= db(level) / (np.sqrt(np.convolve((x ** 2).mean(1), np.ones(2400) / 2400, 'same').max()) + 1e-9); add(effects, x, t)
    if MUSIC:
        tune = load(MUSIC, 'highpass=f=45,equalizer=f=2200:t=q:w=0.7:g=-3')       # a small dip where speech lives
        for start, t0, t1, gain in CUES:
            add(music, cut(tune, start, t1 - t0, gain, rng), t0)
        ms = length * 1000 // SR
        gain = follow(np.where(talking(data['words'], ms), UNDER, OPEN).astype(float)) + 20
        music *= db(np.interp(np.arange(length) * 1000 / SR, np.arange(ms), gain))[:, None]
    save('out/raw.wav', (voice + effects + music) * .6)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/raw.wav', '-af',
                    f'volume={-14 - loudness("out/raw.wav")}dB,alimiter=limit=0.75:level=false:attack=3:release=60', '-ar', str(SR), 'out/mix.wav'], check=True)
    print(f'out/mix.wav  {loudness("out/mix.wav"):.1f} LUFS')
    if MUSIC:
        print('voice above music (want 12 dB or more):')
        for l in data['lines']:
            a, b = int(l['s'] * SR), int(l['e'] * SR); m = rms(music[a:b])
            print(f'  {l["s"]:6.2f}s  ' + ('no music' if m < -90 else f'{rms(voice[a:b]) - m:4.0f} dB') + f'  {l["text"][:50]}')


if __name__ == '__main__':
    main()
