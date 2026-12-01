# Bad Apple!! on pianos

A wall of ~180 pianos (rows of 2–5 octave pianos, each starting on a different note: C, F, A…).
Every key is a pixel: it gets pressed when the video is black at that spot. Keys sounding in the song light up pink.

- `python3 serve.py` → http://localhost:8765 (use this server: `python -m http.server` can't seek the video).
- `bad_apple_arreglo.mid`: hand-made arrangement (midis101.com, 138 BPM) with vocals, guitars, bass and drums. `build_notes.py` turns it into `notes.js`: every pitched track on piano (no drums), grouped into 4 parts — melody, harmony, guitars, bass — each with its own volume, shifted +1.35 s to where the song starts in the video. Three tracks in that MIDI were written in the wrong key (vocal harmony and synth pad a 5th off, bass a 5th off and an octave high); the script fixes them. Shifts were measured by comparing each track's chroma with the real audio.
- Intro (before the vocals, 0–29 s): the arrangement is nearly empty there, so `build_notes.py` fills it with the notes basic-pitch heard in the real audio (close repeats merged into held notes, max 1.2 s) plus a piano rhythm: each bar is `x i x i x i x x x x` (six 8ths alternating low D# / A#, then four 16ths), except bars 6–8 where the MIDI kick roll plays as growing 8ths. On screen, every piano flashes its lowest keys on `x` and its middle keys on `i`. Imitating kick/snare/hats with key clusters was tried and sounded bad. The "Beat (intro)" checkbox turns it off.
- Each part plays on its own band of the wall (melody on top, bass at the bottom), with its own color, and those pianos are tuned to that part's range.
- `bad_apple.mid`: first attempt, the audio transcribed to MIDI with basic-pitch. It sounded bad (instruments and drums become false notes); kept for reference only.
- In "Both" mode the original song plays at 25% volume so the piano stands out.
- Piano sound: Salamander samples downloaded from the internet (Tone.js). MIDI mode needs a connection.
- `bad_apple.mp4` comes from `archivo/dna-video/testdata/`.
