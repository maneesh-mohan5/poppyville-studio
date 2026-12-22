---
name: pv-review-package
description: Prepare the owner-review package for a finished Poppyville episode and list what is still missing. Use for "prepare for review", "package episode N", "is PV-00X ready".
---

# pv-review-package

1. `python -m poppyville init-review <EPISODE_ID>`.
2. `python -m poppyville title-check --episode <script.json> --thumb "<text>"` and put the passing title and
   description in the manifest.
3. List the 10 items and which are missing. A package without a real final `.mp4` is never complete.
4. `python -m poppyville check-publish <EPISODE_ID>` and show the result.
5. Ask the owner to watch the video and reply with a clear yes or no.

**Never** run `python -m poppyville approve` unless the owner has just approved this exact episode in this
conversation. Quote their words as `--evidence`. Never upload; there is no upload command.
