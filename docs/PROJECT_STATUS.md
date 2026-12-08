# Project Status

**Updated:** 2026-12-08  
**Repository:** `maneesh-mohan5/poppyville-studio` (private)

## Source audit and working-copy baseline

- Original archive contains 87 Git-tracked project files.
- Extracted source test suite: **118 passed**.
- Original archive's local Git history was retained in the working copy.
- Permanent main-cast names were migrated throughout source, scripts, storyboards, subtitles, tests and documentation:
  - Kiran → Oliver
  - Anika → Emma
  - Riya → Sophie
  - Kabir → Leo
  - Avi → Max
  - Momo → Charlie
  - Pepper → Daisy
- The old proposed supporting character named Leo is now marked **Name to be decided** to avoid collision with the main-cast child Leo.
- Added `docs/series-introduction.md` as the first planned animation deliverable.
- Existing three episode drafts remain as unselected material. No episode has been selected for production.

## Verified locally

- `python -m pytest -q`: **118 passed**.
- Working tree clean after commits `f109590` and `787d8a0`.
- No video render, paid generation call, or upload was performed.

## GitHub synchronization

The private GitHub repository has the updated project overview and governance/scaffolding files. The full 87-file source tree has not yet been committed to GitHub. The source has been audited and committed in the exported working copy, but not pushed to GitHub. Do not describe the GitHub source import as complete.

## Next engineering work

1. Complete source-tree import into GitHub without overwriting repository governance.
2. Add CI to run the 118-test suite on push and pull request.
3. Develop/approve visual reference sheets for the seven main characters.
4. Write and approve the series-introduction script and narration.
5. Build a controlled end-to-end animation, audio, assembly and QC workflow.

## Controls

- Platform-independent master production; destination-specific exports.
- Episodes are produced only on demand.
- No paid API, credits, subscription or spend without explicit approval.
- No public distribution without approval of the exact final asset.
- No credentials or private tokens in Git.
