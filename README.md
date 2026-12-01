# Bad Apple!! en pianos

Muro de ~180 pianos (filas de pianos de 2 a 5 octavas, cada uno parte en una nota distinta: Do, Fa, La…).
Cada tecla es un píxel: se aprieta si en ese punto del video hay negro. Las teclas que suenan en la canción se pintan rosado.

- `python3 serve.py` → http://localhost:8765 (hace falta este servidor: el de `python -m http.server` no deja adelantar el video).
- `bad_apple_arreglo.mid`: arreglo hecho a mano (midis101.com, 138 BPM): voces, guitarras, bajo y batería. `notes.js` lo pasa todo a piano: sin batería, cada instrumento con su volumen (la melodía más fuerte) y corrido +1,35 s, que es donde parte la canción en el video (medido comparando las notas del MIDI con el audio).
- `bad_apple.mid`: primer intento, el audio convertido a MIDI con basic-pitch. Sonaba mal (mezcla los instrumentos y la batería en notas falsas); queda solo de referencia.
- En "Ambos" la canción original suena al 25 % para que se oiga el piano.
- El sonido de piano son muestras Salamander que se bajan de internet (Tone.js). Sin internet no suena el modo MIDI.
- `bad_apple.mp4` viene de `archivo/dna-video/testdata/`.
