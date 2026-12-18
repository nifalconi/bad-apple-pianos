# Bad Apple!! but the pixels are piano keys and we play the music on them

### ▶ [Play it in your browser](https://nifalconi.github.io/bad-apple-pianos/)

![A wall of pianos lighting up in the shape of Bad Apple!!](preview.png)

~180 pianos stacked into a wall. Every key is a pixel. The song is played on those keys, and **only the keys inside the silhouette light up**, so the music itself paints the video, one note at a time, in the color of whichever instrument is playing.

| | Part | Where it lives on the wall |
|---|---|---|
| 🩷 | **Melody** | top rows |
| 🧡 | **Harmony** | below the melody |
| 🩵 | **Guitars** | the big middle block |
| 💜 | **Bass** | bottom rows |
| 💛 | **Percussion** | one key per piano, on every hit |

A live legend above the wall swells with each part as it plays, so you can tell who's who.

> 🔊 Turn the sound on. The piano samples load from the internet the first time you press Play.

---

## Two ways to watch

Open **⚙ Settings → Mode**.

**1 · Lights** *(default)*
Keys outside the image stay dark. Keys inside glow softly in their row's color, so the shape is always readable. Every note that sounds **flashes almost white and presses its key**, then holds its instrument's color and fades out, with a small halo on neighbouring keys. The same note lights up on every piano that has it, as long as that key is inside the image. A kick makes the whole picture pulse a little.

**2 · Pressed keys** *(the original version, git tag `modo-teclas`)*
The video presses the keys: wherever it's black, the key goes down. The notes being played glow on top in their instrument's color.

Other settings: what you hear (pianos, original audio, both with the original at 25%, or *"the image plays"* for pure chaos), how the drums look, keys per row, invert, and 🎲 a new random layout of pianos.

---

## How it's made

**The wall.** Each row is a chain of 2–5 octave pianos, each starting on a random note (C, F, A…), so the black keys never line up. Each band of rows is tuned to the range of the part it plays.

**The image.** Every frame, the hidden video is drawn into a tiny canvas, one sample per key, and thresholded to black/white. Nothing is pre-rendered: it all runs live in the browser.

**The music.** A hand-made MIDI arrangement, with every instrument moved to piano. Getting it to actually sound like Bad Apple took some detective work:
- Three tracks in the downloaded MIDI were **written in the wrong key** (harmony and pad a 5th off, bass a 5th off and an octave high). Comparing each track's chroma with the real audio in all 12 transpositions found the right shift.
- The MIDI was **1.35 s out of sync** with the video. Cross-correlating it with the audio fixed the timing.
- The arrangement is almost empty for the first 29 s, so the intro and the drums come from a second, fuller MIDI ([Handhule90/badapple-midi](https://github.com/Handhule90/badapple-midi)), whose tempo had to be rescaled from 120 to 138 BPM.

**The drums, on a piano.** Kick = low D#, clap = A#, conga = a soft high D#, played on a second piano sampler that cuts the sound almost instantly. On screen they only tint lit keys, never the dark shape. Things that sounded terrible and were thrown out: fist-on-the-keys clusters, a 12-key "forearm slap" snare, and transcribing the drums from the audio.

**Sound:** [Tone.js](https://tonejs.github.io/) with the Salamander grand piano samples.

---

## Run it locally

```sh
python3 serve.py   # → http://localhost:8765
```

Use `serve.py` and not `python -m http.server`: the plain server can't seek in the video.

To rebuild the notes after changing the arrangement (needs `pretty_midi`):

```sh
python3 build_notes.py   # writes notes.js
```

| File | What it is |
|---|---|
| `index.html` | the whole page |
| `notes.js` | every note: start, length, pitch, velocity, part |
| `build_notes.py` | MIDI → `notes.js`, with the key fixes and the drum mapping |
| `bad_apple_arreglo.mid` | main arrangement (midis101.com) |
| `bad_apple_full.mid` | fuller MIDI used for the intro and drums |
| `bad_apple.mid` | first attempt, audio transcribed with basic-pitch (kept for reference; it sounded bad) |
| `bad_apple.mp4` | the video |

---

*Bad Apple!! is a Touhou song by ZUN, in the arrangement by Alstroemeria Records feat. nomico; the shadow-art video is by Anira. This is a fan project, made for fun.*
