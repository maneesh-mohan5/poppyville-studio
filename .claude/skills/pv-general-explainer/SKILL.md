---
name: pv-general-explainer
description: Plan and prepare original general-audience animated explainers, verified stories, science videos and quizzes in Poppyville Studio.
---

# Poppyville general explainer workflow

Use this skill only when the owner asks to work on the `general_explainer` content mode. The existing `kids_family` mode remains separate and unchanged.

## Required workflow

1. Confirm the selected format: true story, history, how-it-works, science/fact, quiz or practical explainer.
2. For factual topics, prepare a research dossier before writing the final script. Record each factual claim, source URL, publisher, publication date (when available), access date, supporting evidence, uncertainty and reviewer note.
3. Separate verified facts, interpretation, disputed claims and illustrative reconstruction. Never invent a true story, quotation, statistic or source.
4. Write a concise narration-first script with a clear hook, progressive explanation and payoff.
5. Create a shot list in which every visual demonstrates the narration. Use wide, medium and close-up views, purposeful camera movement, diagrams and object cutaways where appropriate. Avoid a static talking head for the whole video.
6. Use original characters, art, music and sound. Do not copy another creator's characters, scripts, scenes, voice identity, artwork or distinctive style.
7. Add timed captions and a render manifest. Mark placeholder art and synthetic demo assets clearly.
8. Run available offline validation and audio/video quality checks. Report tests that could not be run; never claim an unrun test passed.
9. Present the script, storyboard and preview for owner review. A render being ready is not permission to publish.

## First pilot brief

Default technical pilot: “How does a simple ballpoint pen work?” Target 30 seconds, vertical 9:16, English narration. Explain the ball tip, ink transfer and capillary/flow behaviour accurately with an original close-up diagram. Use a local/keyless voice route only if already installed and available; otherwise leave narration as a script and timed caption track.

## Tooling boundaries

- Keep the existing HyperFrames renderer as the current baseline until a measured comparison proves a replacement is better.
- Evaluate the MIT `lubomier/explainer-video-skill` repository as a Remotion workflow reference: https://github.com/lubomier/explainer-video-skill
- Evaluate MIT Manim Community as an optional renderer for technical diagrams: https://github.com/ManimCommunity/manim
- Do not install or vendor either dependency automatically. Pin a reviewed upstream commit and inspect its code, dependencies, licence and network behaviour before adoption.
- Remotion has its own licence terms; do not assume it is OSI open source or suitable for commercial use without checking the current terms.
- Do not enable paid APIs, cloud services, remote asset uploads, subscriptions or credits.
- Do not download large local generative models. The target Windows laptop has limited memory; prefer lightweight deterministic SVG/CSS/HTML animation and existing local tools.

## Safety and publishing

Never upload, schedule, publish, rename a channel, change visibility, or spend money. Never commit generated MP4/WAV files, model binaries, caches or secrets. Keep the kids/family and general-audience release workflows separate. Every final video needs a human audience-classification review.
