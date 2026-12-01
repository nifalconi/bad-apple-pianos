"""Turn the hand-made arrangement (bad_apple_arreglo.mid) into piano notes.js.

Every pitched track goes to piano, grouped into parts that live on different areas of the wall.
Some tracks in this MIDI are written in the wrong key: shifts below were measured by comparing
each track's chroma against the real audio (consistent across the whole song).

The arrangement is almost empty before the vocals start (29 s), so the intro comes from a second
MIDI, bad_apple_full.mid: its drum rhythm (as single piano notes), synth and bass.
"""
import json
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


# ---------- intro: from a second, fuller MIDI ----------
# bad_apple_full.mid (github.com/Handhule90/badapple-midi) has the intro the arrangement lacks:
# drums from bar 1 (used for the whole song), synth and bass from 15 s. Its tempo event sits on track 1, which pretty_midi
# ignores (reads 120 BPM), so times are rescaled to the real 138 BPM. Same 1.35 s offset (measured).
FULL_SCALE = 120 / 138
full = pretty_midi.PrettyMIDI("bad_apple_full.mid")
drum_track = full.instruments[0]
# drums on piano, single notes only: kick -> low D#, clap -> A#, conga -> soft high D#
# (shakers/cabasa 16ths are left out: on piano they turn into noise)
DRUM_MAP = {35: (39, 80), 36: (39, 80), 39: (46, 58), 63: (51, 40)}
for n in drum_track.notes:
    t = n.start * FULL_SCALE + OFFSET
    if n.pitch in DRUM_MAP:  # the whole song (the page has a checkbox to mute it)
        pitch, vel = DRUM_MAP[n.pitch]
        notes.append([round(t, 3), 0.12, pitch, vel, 4])
# synth and bass of the intro (the arrangement only has a pad there)
for idx, part, gain in ((2, 1, 0.6), (8, 3, 0.7)):  # Synth2 -> harmony, Bass2 -> bass
    for n in full.instruments[idx].notes:
        t = n.start * FULL_SCALE + OFFSET
        if t < INTRO_END - 0.05:
            dur = min(max((n.end - n.start) * FULL_SCALE, 0.12), 1.2)
            notes.append([round(t, 3), round(dur, 3), n.pitch, max(1, int(n.velocity * gain)), part])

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
