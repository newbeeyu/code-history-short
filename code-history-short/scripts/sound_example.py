"""What you hear besides the voice. Replace with your own files.

MUSIC: one recording. Prefer real people playing (old records, public-domain
bands); check and write down the licence before you publish.

CUES: (second in the tune, second in the film, second in the film where it stops, loudness in dB)
Stopping the music is a joke tool: silence makes the next sound funny.
Leave sad moments without music.

EFFECTS: (file, second in the film, loudness in dB). Time them from out/words.json.
"""
MUSIC = None          # e.g. 'music/tune.mp3'
CUES = [
    # (0.95, 0.0, 4.1, 0),     # intro under the first line, stops before the punchline
    # (14.9, 5.6, 9.0, 0),     # comes back with the next scene
]
EFFECTS = [
    # ('sfx/click.wav', 4.1, -18),
]
