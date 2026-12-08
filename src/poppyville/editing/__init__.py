"""Editing. All WORKING and free (ffmpeg only, no paid services):

- captions.py   timed captions (SRT) from script dialogue
- animatic.py   preview video from a script: one timed card per shot, with captions
- assemble.py   finished video from clips + voices + sfx + music: fit to 9:16, place audio, duck music,
                normalise loudness (-14 LUFS), attach captions, save a thumbnail
- ffmpeg_tools  shared ffmpeg/ffprobe helpers

Final caption timing should later be re-aligned to the recorded voices (forced alignment): PROPOSED.
Generating the clips, voices and music needs paid services and owner approval: see docs/animation-test-plan.md.
"""
from .captions import build_captions, to_srt

__all__ = ["build_captions", "to_srt"]
