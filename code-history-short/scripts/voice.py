"""Voice the script with edge-tts and export every word's start/end time.

    python voice.py                       # default voice
    python voice.py en-US-BrianNeural +0%  # pick voice and speed
    edge-tts --list-voices                 # see all voices (zh-CN-YunxiNeural for Chinese)

Writes out/voice.wav and out/words.json. Everything else (cuts, actions,
captions, sound effects) is timed from words.json, so regenerate it
whenever the voice or the text changes.
"""
import asyncio, json, os, subprocess, sys, wave
import numpy as np
import edge_tts
from script_example import LINES

VOICE = sys.argv[1] if len(sys.argv) > 1 else 'en-US-BrianNeural'
RATE = sys.argv[2] if len(sys.argv) > 2 else '+0%'
SR = 48000
os.makedirs('out', exist_ok=True)


async def say(text):
    audio, words = b'', []
    async for c in edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary').stream():
        if c['type'] == 'audio':
            audio += c['data']
        elif c['type'] == 'WordBoundary':
            words.append((c['text'], c['offset'] / 1e7, c['duration'] / 1e7))
    return audio, words


def decode(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         input=mp3, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


async def main():
    takes = [await say(t) for _, t, _, _ in LINES]
    pieces, t, lines, words = [np.zeros(int(.1 * SR), np.float32)], .1, [], []
    for (lid, text, pause, zh), (mp3, ws) in zip(LINES, takes):
        x = decode(mp3)
        loud = np.where(np.abs(x) > .02)[0]                      # trim silence around the take
        s0 = max(0, loud[0] - int(.03 * SR))
        x = x[s0:loud[-1] + int(.09 * SR)]
        words += [dict(line=lid, w=w, s=round(t + s - s0 / SR, 3), e=round(t + s + d - s0 / SR, 3)) for w, s, d in ws]
        lines.append(dict(id=lid, s=round(t, 3), e=round(t + len(x) / SR, 3), text=text, zh=zh))
        pieces += [x, np.zeros(int(pause * SR), np.float32)]
        t += len(x) / SR + pause
    a = np.concatenate(pieces)
    a *= .89 / np.abs(a).max()
    with wave.open('out/voice.wav', 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((a * 32767).astype(np.int16).tobytes())
    json.dump(dict(voice=VOICE, rate=RATE, end=round(t, 3), lines=lines, words=words),
              open('out/words.json', 'w'), ensure_ascii=False, indent=1)
    n = sum(len(x[1].split()) for x in LINES)
    print(f'out/voice.wav  {t:.1f} s  {n} words  {round(n / t * 60)} words per minute')


asyncio.run(main())
