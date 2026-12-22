# Foley library

Real dog, cat and people sounds (woof, mew, giggle, laughter, footsteps) that code cannot fake.

1. Find a sound on https://freesound.org and tick the **Creative Commons 0** licence filter (no attribution needed),
   or record it yourself.
2. Download it, then add it (this converts it and records the licence):
   ```
   python -m poppyville foley-add path\to\sound.wav --tags woof,bark --licence CC0 --source https://freesound.org/s/12345/
   python -m poppyville foley-add my-recording.m4a --tags giggle --licence owner-recorded --source "recorded by owner"
   ```
3. `python -m poppyville foley-check` shows which sounds the scripts still need.

Audio files stay out of git; `manifest.json` (licence, source, checksum) is committed. Only CC0 and owner-recorded
sounds are accepted. Never record or use anyone's voice without their permission.
