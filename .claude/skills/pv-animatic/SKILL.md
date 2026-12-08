---
name: pv-animatic
description: Render and review a free, timed storyboard video (animatic) for a Poppyville episode to check pacing before any real animation. Use for "show me the timing", "make an animatic", "preview episode N".
---

# pv-animatic

1. `python -m poppyville animatic episodes/<file>.json` (needs ffmpeg). Output goes to
   `assets/video/animatics/` and is git-ignored.
2. Check the duration it prints matches the script. Extract 4 frames with ffmpeg and look at them: text must not
   run off the frame and every shot's line must fit its time.
3. Tell the owner the file path and anything that felt rushed (lines over 2.6 words/second, shots under 1.5 s).

An animatic is never the episode. The tracker refuses to record it as the video, and it is never uploaded.
