"""Turn the hand-made arrangement (bad_apple_arreglo.mid) into piano notes.js.

Every pitched track goes to piano, grouped into 4 parts that live on different areas of the wall.
Some tracks in this MIDI are written in the wrong key: shifts below were measured by comparing
each track's chroma against the real audio (consistent across the whole song).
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
PARTS = ["melody", "harmony", "guitars", "bass"]

m = pretty_midi.PrettyMIDI("bad_apple_arreglo.mid")
notes = []
for idx, (part, shift, gain) in TRACKS.items():
    for n in m.instruments[idx].notes:
        dur = min(max(n.end - n.start, 0.12), 1.5)
        vel = max(1, min(127, int(n.velocity * gain)))
        notes.append([round(n.start + OFFSET, 3), round(dur, 3), n.pitch + shift, vel, part])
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
