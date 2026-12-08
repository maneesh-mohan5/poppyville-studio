# Project Status

**Updated:** 2026-12-08 (repository continuation)  
**Repository:** `maneesh-mohan5/poppyville-studio` (private)

## Source audit and working-copy baseline

- Original archive contains 87 Git-tracked project files.
- Extracted source test suite: **118 passed**.
- Original archive's local Git history was retained in the working copy.
- Important source-canon discrepancy found during the latest archive re-check: the extracted ZIP still contains the older names (Kiran, Anika, Riya, Kabir, Avi, Momo, Pepper) in `CLAUDE.md` and `bible/character-bible.json`, while the newer GitHub governance docs use Oliver, Emma, Sophie, Leo, Max, Charlie and Daisy. The source import must be blocked until the complete source tree is reconciled to the locked canon. Do not treat the name migration as complete in the archive.
  - Kiran → Oliver
  - Anika → Emma
  - Riya → Sophie
  - Kabir → Leo
  - Avi → Max
  - Momo → Charlie
  - Pepper → Daisy
- The archive still contains a supporting character named Leo, so this collision also needs to be resolved during the canon migration.
- Added `docs/series-introduction.md` as the first planned animation deliverable.
- Existing three episode drafts remain as unselected material. No episode has been selected for production.

## Verified locally

- `python -m pytest -q`: **118 passed**.
- Working tree clean after commits `f109590` and `787d8a0`.
- No video render, paid generation call, or upload was performed.

## GitHub synchronization

The private GitHub repository has the updated project overview, governance/scaffolding, Claude continuity instructions, automation architecture, series-introduction brief and publishing safeguards. A GitHub Actions test workflow has now been added. The full 87-file source tree has not yet been committed to GitHub. The workflow cannot provide meaningful CI coverage until the source tree and tests are imported. Do not describe the GitHub source import as complete.

## Next engineering work

1. Complete source-tree import into GitHub without overwriting repository governance.
2. Reconcile the source archive's outdated character canon with the locked cast before importing it; preserve original history and avoid overwriting current governance.
3. Activate CI coverage after the source tree and tests are imported.
4. Develop/approve visual reference sheets for the seven main characters, using the new claymation direction as a style reference rather than copying the example.
5. Write and approve the series-introduction script and narration.
6. Build a controlled end-to-end animation, audio, assembly and QC workflow.

## Controls

- Platform-independent master production; destination-specific exports.
- Episodes are produced only on demand.
- No paid API, credits, subscription or spend without explicit approval.
- No public distribution without approval of the exact final asset.
- No credentials or private tokens in Git.
