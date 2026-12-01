# Bad Apple!! en pianos

Muro de ~180 pianos (filas de pianos de 2 a 5 octavas, cada uno parte en una nota distinta: Do, Fa, La…).
Cada tecla es un píxel: se aprieta si en ese punto del video hay negro. Las teclas que suenan en la canción se pintan rosado.

- `python3 serve.py` → http://localhost:8765 (hace falta este servidor: el de `python -m http.server` no deja adelantar el video).
- `bad_apple.mid` / `notes.js`: el audio pasado a MIDI con basic-pitch (Spotify), 2839 notas. Para rehacerlo:
  `.venv/bin/basic-pitch --onset-threshold 0.35 --frame-threshold 0.2 --minimum-note-length 80 out audio.wav`
- El sonido de piano son muestras Salamander que se bajan de internet (Tone.js). Sin internet no suena el modo MIDI.
- `bad_apple.mp4` viene de `archivo/dna-video/testdata/`.
