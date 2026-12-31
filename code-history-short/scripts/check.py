"""Look at the finished film the way a viewer would, before you send it out.

    python check.py out/demo.mp4

Writes out/check.jpg (first, middle and last picture of every shot) and prints
length, frame count, loudness, frozen or black stretches and how the camera
time is split. If opencv-python is not installed the camera line is skipped.
"""
import re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

w, h = 216, 384


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True).stdout
    a, b, rate, n = out.strip().split(',')[:4]
    return int(a), int(b), eval_rate(rate), int(n)


def eval_rate(r):
    p, _, q = r.partition('/')
    return float(p) / float(q or 1)


def frames(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def cuts(F):
    """A cut is a jump far bigger than the motion around it. Hidden cuts (something wipes the lens) are not counted."""
    d = np.r_[0, [np.abs(a.astype(np.int16) - b).mean() for a, b in zip(F[:-1:1, ::4, ::4], F[1::1, ::4, ::4])]]
    near = np.array([np.median(np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]]) for i in range(len(d))])
    return d, [0] + [i for i in range(4, len(d) - 4) if d[i] > 18 and d[i] > 3.5 * near[i] and d[i] == d[max(0, i - 4):i + 5].max()]


def runs(mask, least):
    out, start = [], None
    for i, m in enumerate(np.r_[mask, False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            if i - start >= least:
                out.append((start, i))
            start = None
    return out


def camera(F, cut):
    import cv2
    speed = []
    for i in range(1, len(F)):
        if i in cut:
            continue
        a, b = (cv2.cvtColor(F[j], cv2.COLOR_RGB2GRAY) for j in (i - 1, i))
        p = cv2.goodFeaturesToTrack(a, 200, .01, 6)
        if p is None or len(p) < 12:
            continue
        q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None)
        M = cv2.estimateAffinePartial2D(p[ok == 1], q[ok == 1])[0] if ok.sum() >= 6 else None
        if M is None:
            continue
        c = np.array([w / 2, h / 2]); s = np.hypot(M[0, 0], M[1, 0])
        speed.append(np.linalg.norm(M[:, :2] @ c + M[:, 2] - c) * 1080 / w + abs(np.log(s)) * 1100)
    v = np.array(speed)
    print(f'camera   still {np.mean(v < 1.2):.0%}   slow {np.mean((v >= 1.2) & (v < 6)):.0%}   fast {np.mean(v >= 6):.0%}   (compare with your reference film)')


def main(path):
    W, H, fps, n = probe(path); F = frames(path); d, cut = cuts(F); ends = cut[1:] + [len(F)]
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs, peak = re.findall(r'I:\s+(-?[\d.]+) LUFS', log), re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)
    print(f'{W}x{H}  {fps:g} fps  {len(F)} pictures (file says {n})  {len(F) / fps:.1f} s  {len(cut)} shots, middle length {np.median(np.subtract(ends, cut)) / fps:.1f} s')
    print(f'sound    {lufs[-1] if lufs else "none"} LUFS, peak {peak[-1] if peak else "-"} dB   (aim for about -14 LUFS, peak under -1)')
    for name, mask, least in (('frozen', d < .02, fps * .8), ('black', F[:, ::4, ::4].mean((1, 2, 3)) < 6, 3)):
        for a, b in runs(mask, least):
            print(f'{name:8s} {a / fps:.2f}-{b / fps:.2f}s: on purpose?')
    try:
        camera(F, set(cut))
    except ImportError:
        print('camera   skipped (pip install opencv-python)')
    cols = 4; rows = -(-len(cut) // cols); sheet = Image.new('RGB', (cols * (3 * 110 + 14), rows * 218), '#1d1b2e'); ink = ImageDraw.Draw(sheet)
    for k, (a, b) in enumerate(zip(cut, ends)):
        x, y = k % cols * (3 * 110 + 14), k // cols * 218
        for m, i in enumerate((a + 1, (a + b) // 2, b - 2)):
            sheet.paste(Image.fromarray(F[min(max(i, a), b - 1)]).resize((108, 192)), (x + m * 110, y + 20))
        ink.text((x + 4, y + 4), f'shot {k + 1}   {a / fps:.2f}-{b / fps:.2f}s', fill='#ffd43b')
    sheet.save('out/check.jpg', quality=90)
    print('out/check.jpg  look for: hands that miss their prop, captions over faces, wrong joints, things that jump')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'out/demo.mp4')
