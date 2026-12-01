"""Turn the hand-made arrangement (bad_apple_arreglo.mid) into piano notes.js.

Every pitched track goes to piano, grouped into parts that live on different areas of the wall.
Some tracks in this MIDI are written in the wrong key: shifts below were measured by comparing
each track's chroma against the real audio (consistent across the whole song).

The arrangement is almost empty before the vocals start (29 s), so the intro is filled from the
real audio: drum hits found with onset detection (played as piano "percussion") plus the notes
basic-pitch heard there (bad_apple.mid).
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

near = lambda t, ts, w=0.06: any(abs(t - u) < w for u in ts)
hits = sorted(set(round(t, 2) for t in list(low) + kicks))
dedup = []
for t in hits:  # the MIDI kick and the detected low hits are the same drum
    if not dedup or t - dedup[-1] > 0.06:
        dedup.append(t)
# Piano as a drum kit (like prepared/percussive piano playing). The page plays part 4 on a
# separate sampler with dampers that cut fast, so these sound like hits, not notes.
for t in mid:                        # snare: forearm slap, a dozen adjacent keys around middle C
    if not near(t, dedup):
        for p in range(60, 72):
            notes.append([round(float(t), 3), 0.06, p, 42, 4])
for t in high:                       # hi-hat / cymbal: the two top keys, tiny and quiet
    for p in (107, 108):
        notes.append([round(float(t), 3), 0.05, p, 45, 4])

bp = pretty_midi.PrettyMIDI("bad_apple.mid")  # basic-pitch transcription of the audio
bp_notes = [n for i in bp.instruments for n in i.notes]
used = set()
for t in dedup:  # kick: fist on the lowest keys. basic-pitch hears these drums as C2, D2, E2…,
    # so the cluster follows that contour, moved to the bottom of the keyboard
    tom = [n for n in bp_notes if abs(n.start - t) < 0.06 and n.pitch < 48]
    used.update(id(n) for n in tom)
    base = 21 + max(0, min(8, (tom[0].pitch - 36) if tom else 3))
    for p in (base, base + 1, base + 2, base + 3):
        notes.append([round(t, 3), 0.1, p, 105, 4])
    notes.append([round(t, 3), 0.1, base + 12, 70, 4])
for n in bp_notes:
    if id(n) in used:
        continue
    if 1.0 < n.start < INTRO_END - 0.05 and 30 <= n.pitch <= 84 and n.velocity >= 30:
        part = 3 if n.pitch < 53 else 1
        notes.append([round(n.start, 3), round(min(max(n.end - n.start, 0.12), 1.5), 3), n.pitch,
                      min(110, int(n.velocity * 0.9)), part])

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
