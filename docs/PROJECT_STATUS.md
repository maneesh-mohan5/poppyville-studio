# Project Status

**Updated:** 2026-12-08 (repository continuation)  
**Repository:** `maneesh-mohan5/poppyville-studio` (private)

## Source audit and working-copy baseline

- Original archive contains 87 Git-tracked project files.
- Extracted source test suite: **118 passed**.
- Original archive's local Git history was retained in the working copy.
- Added `docs/series-introduction.md` as the first planned animation deliverable.
- Existing three episode drafts remain as unselected material. No episode has been selected for production.

## Source import and canon migration (branch `import-source-tree`, pending owner review)

- The source archive was pushed unchanged to branch `source-import` (head `7244c55`, original history kept).
- Branch `import-source-tree` starts from `main` and merges `source-import` with `--allow-unrelated-histories`, so both histories are preserved. It reaches `main` only through an owner-approved pull request.
- Conflicts resolved: `README.md` and `CLAUDE.md` keep `main`'s governance text as the base and add the source tree's commands, layout and operational rules; `.gitignore` is the union of both rule sets. No governance rule was dropped.
- Character canon migrated across the whole source tree (code, tests, bible, episode JSON/MD/SRT, storyboards, stories, reports, original brief), including lower-case IDs and upper-case headings:
  - Kiran → Oliver
  - Anika → Emma
  - Riya → Sophie
  - Kabir → Leo
  - Avi → Max
  - Momo → Charlie
  - Pepper → Daisy
- The archive's separate supporting character "Leo" (a friend of the son, loves trucks) was renamed **first** to the placeholder `NEIGHBOUR_TBD` (ID `neighbour_tbd`) so it is not merged with the main-cast Leo. **Owner decision needed:** choose its permanent name.
- Episode 002's title is now "Charlie and the Muddy Garden".

## Verified locally (branch `import-source-tree`)

- `python -m pytest -q`: **118 passed** (Python 3.13, Windows).
- `python -m poppyville validate --all` (with `PYTHONPATH=src`): PV-001, PV-002, PV-003 **PASS**, each with the existing human safety-review warning.
- `python -m poppyville render-bible` regenerates `bible/character-bible.md` and `bible/neighbourhood.md` with no differences, so the generated pages match the migrated JSON.
- No video render, paid generation call, or upload was performed.

## Free video tools (branch `free-assembly-tools`, pending owner review)

- `animatic`: preview video from any script, one timed card per shot with captions. Working.
- `init-assembly` / `assemble`: finished 9:16 video from clips, voices, sfx and music (fit, trim, place, duck,
  -14 LUFS, captions, thumbnail); missing media gives a clearly marked draft. Working, tested with synthetic media.
- `video-qc`: automatic technical checks. Working. Human visual rubric and child-safety audit still required.
- Not built: generating clips, voices or music (needs paid services and owner approval).

## GitHub synchronization

The private GitHub repository has the project overview, governance/scaffolding, Claude continuity instructions, automation architecture, series-introduction brief and publishing safeguards on `main`. The full source tree and tests are on `import-source-tree`, awaiting review; the GitHub Actions test workflow runs on that pull request. Do not describe the import as complete until the pull request is merged.

## Next engineering work

1. Owner reviews and merges the `import-source-tree` pull request; confirm CI passes on it.
2. Owner chooses the permanent name for `NEIGHBOUR_TBD`; replace the placeholder everywhere.
3. Develop/approve visual reference sheets for the seven main characters, using the new claymation direction as a style reference rather than copying the example.
4. Write and approve the series-introduction script and narration.
5. Build a controlled end-to-end animation, audio, assembly and QC workflow.

## Controls

- Platform-independent master production; destination-specific exports.
- Episodes are produced only on demand.
- No paid API, credits, subscription or spend without explicit approval.
- No public distribution without approval of the exact final asset.
- No credentials or private tokens in Git.
