"""Turn the hand-made arrangement (bad_apple_arreglo.mid) into piano notes.js.

Every pitched track goes to piano, grouped into parts that live on different areas of the wall.
Some tracks in this MIDI are written in the wrong key: shifts below were measured by comparing
each track's chroma against the real audio (consistent across the whole song).

The arrangement is almost empty before the vocals start (29 s), so the intro is filled from the
real audio: the notes basic-pitch heard there (bad_apple.mid), plus a simple low beat.
"""
import json
import subprocess
import tempfile

import librosa
import numpy as np
import pretty_midi

OFFSET = 1.35  # the song starts 1.35 s into the video
# track index -> (part, semitone shift, gain)
TRACKS = {
    0: (0, 0, 1.0),     # vocals (melody)
    1: (0, 0, 1.0),
    2: (1, 5, 0.55),    # vocal harmony, written a 5th off
    3: (1, 5, 0.55),
    4: (1, 0, 0.5),     # saw synth pad
    5: (2, 0, 0.3),     # overdrive guitars
    6: (2, 0, 0.36),
    7: (3, -17, 0.75),  # synth bass, written a 5th off and an octave too high
}
PARTS = ["melody", "harmony", "guitars", "bass", "percussion"]
INTRO_END = 29.1  # vocals and guitars come in here

m = pretty_midi.PrettyMIDI("bad_apple_arreglo.mid")
notes = []
for idx, (part, shift, gain) in TRACKS.items():
    for n in m.instruments[idx].notes:
        dur = min(max(n.end - n.start, 0.12), 1.5)
        vel = max(1, min(127, int(n.velocity * gain)))
        notes.append([round(n.start + OFFSET, 3), round(dur, 3), n.pitch + shift, vel, part])


# ---------- intro: from the real audio ----------
def band_onsets(S, freqs, lo, hi, sr, hop, delta=0.3):
    band = librosa.amplitude_to_db(S[(freqs >= lo) & (freqs < hi)])
    env = librosa.onset.onset_strength(S=band, sr=sr)
    return librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time", delta=delta)


with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "bad_apple.mp4", "-t", str(INTRO_END),
                    "-vn", "-ac", "1", "-ar", "22050", tmp.name], check=True)
    y, sr = librosa.load(tmp.name, sr=22050)
y = librosa.effects.percussive(y, margin=3)  # drop bass/pads so only drum hits remain
hop = 256
S = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop))
freqs = librosa.fft_frequencies(sr=sr, n_fft=1024)
low = band_onsets(S, freqs, 20, 150, sr, hop)
mid = band_onsets(S, freqs, 150, 2000, sr, hop, delta=0.2)
high = band_onsets(S, freqs, 5000, 11000, sr, hop, delta=0.2)
kicks = [n.start + OFFSET for i in m.instruments if i.is_drum for n in i.notes if n.start + OFFSET < INTRO_END]

# Intro rhythm, one bar = 16 sixteenths (138 BPM, beat 1 = song start). Bar pattern as heard:
#   x i x i x i x x x x  -> six 8ths alternating kick/snare, then four 16ths on beat 4
# x = low D#, i = A# (a 5th up). Onset detection on the audio was too noisy to use hit by hit;
# it does confirm kick on beat 1 and a 16th fill on beat 4 of each bar.
BEAT = 60 / 138
Q = BEAT / 4
BAR = [(0, "x"), (2, "i"), (4, "x"), (6, "i"), (8, "x"), (10, "i"),
       (12, "x"), (13, "x"), (14, "x"), (15, "x")]
PITCH = {"x": 39, "i": 46}
ROLL_START, ROLL_END = OFFSET + 5 * 16 * Q, OFFSET + 8 * 16 * Q  # bars 6-8: the MIDI kick roll


def pattern_bar(bar, vel):
    t0 = OFFSET + bar * 16 * Q
    for k, hit in BAR:
        accent = 1.0 if k in (0, 8) else 0.8
        notes.append([round(t0 + k * Q, 3), 0.12, PITCH[hit], int(vel * accent), 4])


bar = 0
while OFFSET + bar * 16 * Q < INTRO_END - 0.1:
    t0 = OFFSET + bar * 16 * Q
    if ROLL_START <= t0 < ROLL_END:
        pass  # covered by the kick roll below
    else:
        pattern_bar(bar, 80 if t0 < ROLL_START else 62)  # softer once the pad comes in
    bar += 1
# build-up: the MIDI kick plays straight 16ths here; on piano 8ths read better, growing louder
for t in kicks:
    k = round((t - OFFSET) / Q)
    if ROLL_START - Q / 2 <= t < ROLL_END - Q / 2 and k % 2 == 0:
        grow = (t - ROLL_START) / (ROLL_END - ROLL_START)
        notes.append([round(OFFSET + k * Q, 3), 0.12, 39, int(55 + 35 * grow), 4])
dedup = sorted(set(list(low) + kicks))

bp = pretty_midi.PrettyMIDI("bad_apple.mid")  # basic-pitch transcription of the audio
bp_notes = [n for i in bp.instruments for n in i.notes]
used = set()
for t in dedup:  # basic-pitch hears the intro drums as low notes (C2, D2, E2…): skip those
    used.update(id(n) for n in bp_notes if abs(n.start - t) < 0.06 and n.pitch < 48)
intro = sorted((n.start, n.end, n.pitch, n.velocity) for n in bp_notes if id(n) not in used
               and 1.0 < n.start < INTRO_END - 0.05 and 30 <= n.pitch <= 84 and n.velocity >= 30)
# basic-pitch hears the intro's held synth notes as the same key hit over and over:
# merge close repeats of a pitch into one held note (up to 1.2 s; longer lingered too much)
held = {}
merged = []
for start, end, pitch, vel in intro:
    cur = held.get(pitch)
    if cur and start - cur[1] < 0.25 and end - cur[0] < 1.2:
        cur[1] = max(cur[1], end)
        cur[3] = max(cur[3], vel)
        continue
    cur = [start, end, pitch, vel]
    held[pitch] = cur
    merged.append(cur)
for start, end, pitch, vel in merged:
    part = 3 if pitch < 53 else 1
    notes.append([round(start, 3), round(min(max(end - start, 0.2), 1.2), 3), pitch,
                  min(100, int(vel * 0.85)), part])

notes.sort()

out, last = [], {}
for s, d, p, v, part in notes:  # same key twice within 30 ms in one part: keep one
    k = (part, p)
    if k in last and s - last[k][0] < 0.03:
        last[k][3] = max(last[k][3], v)
        continue
    x = [s, d, p, v, part]
    out.append(x)
    last[k] = x

with open("notes.js", "w") as f:
    f.write("window.PARTS=" + json.dumps(PARTS) + ";\n")
    f.write("window.NOTES=" + json.dumps(out, separators=(",", ":")) + ";\n")
for i, name in enumerate(PARTS):
    ps = [x[2] for x in out if x[4] == i]
    print(f"{name}: {len(ps)} notes, range {min(ps)}-{max(ps)}")
