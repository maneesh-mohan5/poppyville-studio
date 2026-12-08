# Poppyville Progress Report 003 (overnight, 8-9 Dec 2026)

_Unattended overnight run, as the owner asked. Reading used: "complete the full setup" = finish everything that can be
built and verified for free from the cloud workspace, without buying, uploading or publishing anything, without
recording any approval, and without making the owner's open creative decisions._

## Summary

The project now installs and runs from a fresh copy of GitHub with one command, and a **complete local production
pipeline exists**: script → voices → original music and sound effects → animated scenes → render → loudness-normalised
final MP4 → automatic QC. It ran end to end tonight for PV-003 and PV-001 (tech tests with placeholder art).
**No episode video exists yet**, because the character art and voices need your decisions.

## Done tonight (all verified)

| Item | Status | Evidence |
|---|---|---|
| Fixed: `python -m poppyville` failed on a fresh computer | WORKING | `pyproject.toml`; `python -m pip install -e ".[test]"`; verified in a clean environment from GitHub |
| Setup checker `python scripts/doctor.py` | WORKING | All items OK on a fresh clone (a timeout bug it showed was fixed) |
| Series introduction "Welcome to Poppyville" (50 s, all 7 characters) | DRAFT for your review | Pull request #3; validator PASS; timing preview rendered |
| One-time `series_introduction` category | WORKING | Planner never schedules it; only one allowed |
| Production engine: `python -m poppyville produce` | WORKING (tech-test level) | PV-003 and PV-001 rendered 1080x1920, 24 fps; QC pass (-14.4 LUFS, -1.3 dBTP) |
| Procedural music + sound effects (original, deterministic) | WORKING | Same script → identical audio; animal/human sounds listed as "needs foley", never faked |
| Kokoro voice adapter + proposed voice map | IMPLEMENTED, untested with the real engine | Model download is blocked in the cloud; tested with a stand-in voice |
| Automatic media QC (10 checks) | WORKING | Caught a raw render at -27.8 LUFS; final passes |
| Honest statuses READY / TECH TEST / BLOCKED | WORKING | Real mode is BLOCKED tonight: no voices, no approved art |
| Tech tests can never be recorded as episodes | WORKING | Tracker refuses `*techtest*` and animatics |
| CI on GitHub (Node 24 actions, package install) | WORKING | Green on every push to `main` |
| Superseded PR #1 | Closed with an explanation | Reopenable |
| PR #2 (daily local production) conflict | Resolved by a merge commit on its branch | Mergeable; not merged (your decision) |
| Tests | 161 passed | Local, fresh clone and CI |

## Not done, and why

| Item | Why |
|---|---|
| Setup on your laptop | Your computer was offline all night (tried twice). Morning steps below. |
| Real voices | Kokoro's model must download on your laptop; then you listen and approve the voice map. |
| Character art | Style and designs are your decision (`/pv-style-test`). Until then every run is a tech test. |
| Daily cloud script task prompt | It was created outside this session, so only you can edit it. Its instructions defer to `CLAUDE.md`, which now carries the corrected notes. Next run: 07:01 IST. |
| Roadmap / PROJECT_STATUS | Left unchanged to avoid new conflicts with PR #2, which edits both. |

## Your decisions, in order

1. **PR #2** (daily local production on your laptop): merge it if it matches your intent. When it merges, the cloud
   "daily story draft" task stops by itself (its preconditions no longer hold); disable it on its settings page if you
   prefer a clean stop.
2. **PR #3**: read "Welcome to Poppyville"; approve, change or reject.
3. **Art style**: run `/pv-style-test` in Claude Code and pick one.
4. **Voices**: after installing Kokoro, listen and approve `config/voices.json`.
5. **The friend's name** (`leos_friend`).

## Morning steps on your laptop (about 20 minutes)

```
git clone https://github.com/maneesh-mohan5/poppyville-studio.git
cd poppyville-studio
python -m pip install -e ".[test]"
python scripts/doctor.py
npx skills add heygen-com/hyperframes
python -m poppyville produce episodes/episode-003-five-apples.json --tech-test
```
Then open Claude Code in the folder and type `/pv-session`.

## Known limits

- Placeholder puppets are simple shapes, and seven characters in one shot overlap; real art needs group staging.
- Mouth movement is a simple flap timed to captions, not phoneme lip-sync.
- Render speed on an 8 GB laptop is unmeasured.

Spent: $0. Uploaded: nothing. Approved: nothing.
