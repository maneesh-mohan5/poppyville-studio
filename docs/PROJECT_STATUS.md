# Project Status

**Status date:** 2026-12-08  
**GitHub repository:** `maneesh-mohan5/poppyville-studio` (private)  
**Default branch:** `main`

## Source archive audit

The original `poppyville-studio.zip` was extracted and inspected.

- 87 files were tracked in the original local Git repository.
- Original Git history was preserved in an exported Git bundle.
- The project contains the story bible, three pilot scripts and subtitles, three storyboard pairs, planning data, CLI, validators, tracker, publishing gate, cost estimator, and tests.
- The archive's reported 118 tests were independently rerun: **118 passed**.
- CLI help was verified with `PYTHONPATH=src python -m poppyville --help`.
- No video generation, voice/music integration, final video assembly, or YouTube uploader is complete; those remain future work.
- No paid services were activated, no credits were spent, and no videos were uploaded.

## Canon migration

The seven main characters were renamed throughout the source files and tests:

| Previous | Permanent name |
|---|---|
| Kiran | Oliver |
| Anika | Emma |
| Riya | Sophie |
| Kabir | Leo |
| Avi | Max |
| Momo | Charlie |
| Pepper | Daisy |

The main-cast migration is committed in the exported local Git history as `00f5f2b`.

**Open canon issue:** the old proposed supporting cast also contains a character named Leo (Kabir's friend). This conflicts with the new main-cast name Leo. That supporting character remains unapproved and must be renamed or removed before use; no replacement name has been invented.

## Exports

Both files are stored in the ChatGPT Library under `/Poppyville/`:

- `poppyville-studio-complete.zip` — full source tree, excluding the internal `.git` directory.
- `poppyville-studio.bundle` — Git bundle preserving the original commit history plus the character-name migration commit.

## GitHub sync status

The GitHub repository currently contains the governance and project-scaffolding files created in this workflow. **The 87-file source tree has not yet been committed to GitHub.** The source audit and tests above were run against the exported local archive, not against GitHub Actions.

## Next engineering gate

1. Import the audited source tree into this private GitHub repository without overwriting the governance README and operating rules.
2. Reconcile the proposed supporting-cast Leo name collision.
3. Add continuous integration to rerun the 118 tests on every push and pull request.
4. Continue the animation pipeline only after character reference designs are approved.

## Hard controls

- Episodes are created only on demand.
- No automatic generation, scheduling, upload, or public release.
- No upload or public release without explicit approval of the exact final asset.
- No paid API, credits, subscription, or other spend without explicit approval.
- No credentials or private tokens in Git.
