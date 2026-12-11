# Upload sheet: general-audience shorts

Video files are in `video/out/` (not stored in git; rebuild any time, see "Making a new short" below).
All six are 1080x1920 vertical, 30 fps. They are made entirely on this laptop with free tools:

- Remotion animation
- Kokoro voices
- music and sound effects generated in code

Nothing is licensed from anyone else. The characters (Benny, Pip, the emu) are original.

**Before each upload, the owner decides:**

- **Made for kids:** choose **No**. This is general-audience content, and the owner confirms this for every video.
- **Altered or synthetic content (YouTube):** **No** is the usual answer. The videos are cartoons, and the voices are computer voices, but nothing realistic is faked. If unsure, ticking "Yes" is harmless.
- **Watermarks:** none yet. They will be added later, as the owner asked.

| # | File | Length | Type |
|---|---|---|---|
| GS-0001 | `GS-0001-the-hole.mp4` | 36 s | Comedy story with a dream twist (fiction) |
| GS-0002 | `GS-0002-nine-ninety-nine.mp4` | 34 s | Money psychology (sourced) |
| GS-0003 | `GS-0003-emu-war.mp4` | 52 s | True story, history (sourced) |
| GS-0004 | `GS-0004-riddle-footsteps.mp4` | 18 s | Riddle |
| GS-0005 | `GS-0005-vending-machine.mp4` | 31 s | Absurd comedy loop (fiction) |
| GS-0006 | `GS-0006-spotlight-effect.mp4` | 33 s | Psychology (sourced) |

## Titles, descriptions, hashtags

**GS-0001**
- **Title:** He fell into a hole and found gold... then this happened
- **Description:** Benny's worst day turns into his best day. Or does it? Wait for the ending. 👀
- **Hashtags:** #shorts #animation #funny #story #plottwist

**GS-0002**
- **Title:** Why $9.99 tricks your brain
- **Description:** It's one cent cheaper, but your brain sees "9". The left-digit effect explained in 30 seconds.
- **Hashtags:** #shorts #psychology #money #brain #facts
- **Source:** Wikipedia, "Psychological pricing" (Thomas & Morwitz 2005; 1997 price-ending study)

**GS-0003**
- **Title:** The war Australia lost... to birds 🐦
- **Description:** In 1932 the Australian army went up against 20,000 emus. It did not go to plan. A true story.
- **Hashtags:** #shorts #history #truestory #emuwar #australia
- **Source:** Wikipedia, "Emu War"

**GS-0004**
- **Title:** Can you solve this riddle in 3 seconds?
- **Description:** Pause before the answer! Tell me in the comments if you got it. 🧠
- **Hashtags:** #shorts #riddle #brainteaser #quiz #puzzle

**GS-0005**
- **Title:** Never press the REFUND button
- **Description:** One coin. One vending machine. One very hungry little blob.
- **Hashtags:** #shorts #animation #funny #comedy #loop

**GS-0006**
- **Title:** Nobody is looking at you (and that's science)
- **Description:** It's called the spotlight effect: we think people notice us far more than they really do.
- **Hashtags:** #shorts #psychology #confidence #brain #facts
- **Source:** Wikipedia, "Spotlight effect" (Gilovich, Medvec & Savitsky 2000)

## Known limits (honest notes)

- **Single source for the factual videos.** GS-0002, 0003 and 0006 each rest on one source, a Wikipedia article that cites the original studies. The narration is worded to match exactly what was checked; each `research.json` has the details.
- **Background characters look alike.** In GS-0006 the crowd reuses Benny's face with different hair and hoodie colours.

## Making a new short

1. Write `shorts/<id>/short.json`: the scenes, the lines (narrator or character), the sound effects and the music mood.
2. Build the voices, music and timing:

   ```powershell
   $env:PYTHONPATH="src"; .\.venv\Scripts\python.exe -m poppyville.general.shorts shorts\<id>\short.json video\public\<id>
   ```

3. Draw the scenes in `video/src/shorts/<Name>.tsx`, using the kit in `video/src/kit` (Benny, Pip, Emu, captions, camera, effects).
4. Register the scene file in `video/src/Root.tsx`.
5. Render the video from the `video` folder:

   ```powershell
   npx remotion render src/index.ts <CompositionId> out/<file>.mp4 --concurrency=2 --crf=20
   ```
