# Bad Apple!! on pianos

A wall of ~180 pianos (rows of 2–5 octave pianos, each starting on a different note: C, F, A…).
Every key is a pixel: it gets pressed when the video is black at that spot. Keys sounding in the song light up pink.

- `python3 serve.py` → http://localhost:8765 (use this server: `python -m http.server` can't seek the video).
- `bad_apple_arreglo.mid`: hand-made arrangement (midis101.com, 138 BPM) with vocals, guitars, bass and drums. `build_notes.py` turns it into `notes.js`: every pitched track on piano (no drums), grouped into 4 parts — melody, harmony, guitars, bass — each with its own volume, shifted +1.35 s to where the song starts in the video. Three tracks in that MIDI were written in the wrong key (vocal harmony and synth pad a 5th off, bass a 5th off and an octave high); the script fixes them. Shifts were measured by comparing each track's chroma with the real audio.
- Intro (before the vocals, 0–29 s): the arrangement is nearly empty there, so `build_notes.py` fills it from the real audio — drum hits by onset detection (on the percussive part of the audio) and the notes basic-pitch heard. Drums are played the way a pianist would fake them: kick = two of the lowest keys plus an octave, snare = a small 4-key slap around middle C, hi-hat = the top key, all quiet. Off by default (it sounded bad); the "Piano drums (intro)" checkbox turns it on. The page plays them on a second piano sampler whose dampers cut almost instantly, and every piano on the wall flashes yellow on its low/middle/top keys with each hit.
- Each part plays on its own band of the wall (melody on top, bass at the bottom), with its own color, and those pianos are tuned to that part's range.
- `bad_apple.mid`: first attempt, the audio transcribed to MIDI with basic-pitch. It sounded bad (instruments and drums become false notes); kept for reference only.
- In "Both" mode the original song plays at 25% volume so the piano stands out.
- Piano sound: Salamander samples downloaded from the internet (Tone.js). MIDI mode needs a connection.
- `bad_apple.mp4` comes from `archivo/dna-video/testdata/`.
