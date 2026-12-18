# Bad Apple!! but the pixels are piano keys and we play the music on them

**▶ Live: https://nifalconi.github.io/bad-apple-pianos/**

A wall of ~180 pianos (rows of 2–5 octave pianos, each starting on a different note: C, F, A…).
Two modes (⚙ Settings → Mode):

- **Mode 1 · Lights** (default): keys outside the image stay dark; keys inside always glow softly in their band's color so the image stays readable. Every sounding note pours energy into its key and a halo around it (same pitch on every piano): a near-white flash and key press at the attack, full part color while held, fade after release, weaker on neighbours. Each key takes the color of the part giving it the most energy, so the silhouette ripples in the colors of whoever is playing. A kick brightens the whole image a little.
- **Mode 2 · Pressed keys** (the first version; git tag `modo-teclas`): every key is a pixel and goes down when the video is black there; the keys sounding in the song light up in their part's color on top.
- A live legend above the wall (always visible, even when the controls hide) shows Melody / Harmony / Guitars / Bass / Percussion: each chip lights up and swells while that part plays, so you can tell which color is which instrument.

- `python3 serve.py` → http://localhost:8765 (use this server: `python -m http.server` can't seek the video).
- `bad_apple_arreglo.mid`: hand-made arrangement (midis101.com, 138 BPM) with vocals, guitars, bass and drums. `build_notes.py` turns it into `notes.js`: every pitched track on piano (no drums), grouped into 4 parts — melody, harmony, guitars, bass — each with its own volume, shifted +1.35 s to where the song starts in the video. Three tracks in that MIDI were written in the wrong key (vocal harmony and synth pad a 5th off, bass a 5th off and an octave high); the script fixes them. Shifts were measured by comparing each track's chroma with the real audio.
- Intro (before the vocals, 0–29 s): the arrangement is nearly empty there, so it comes from a second MIDI, `bad_apple_full.mid` ([Handhule90/badapple-midi](https://github.com/Handhule90/badapple-midi)): its drums as single piano notes (kick = low D#, clap = A#, conga = soft high D#; shakers left out) plus its synth and bass from 15 s. Its tempo event is on track 1 (pretty_midi reads 120 BPM), so times are rescaled to 138. On screen the drums do not cover the image: by default one key per piano gets a light yellow tint (the lowest on the kick, the middle one, weaker, on claps/congas), only on lit keys — never on the dark part of the image; "Drums look" also offers a line under every piano, or nothing. Earlier tries — key clusters imitating a drum kit, a hand-written rhythm, basic-pitch notes — sounded worse. The same drum mapping plays through the whole song, a bit quieter than the piano; it is always on.
- Each part plays on its own band of the wall (melody on top, bass at the bottom), with its own color, and those pianos are tuned to that part's range.
- `bad_apple.mid`: first attempt, the audio transcribed to MIDI with basic-pitch. It sounded bad (instruments and drums become false notes); kept for reference only.
- In "Both" mode the original song plays at 25% volume so the piano stands out.
- Piano sound: Salamander samples downloaded from the internet (Tone.js). MIDI mode needs a connection.
- `bad_apple.mp4` comes from `archivo/dna-video/testdata/`.
