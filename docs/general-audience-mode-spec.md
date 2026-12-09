# Poppyville — General Audience Animated Stories & Explainers
**Status:** strategy expansion specification; not a public channel rebrand.
**Repository remains:** mane​​esh-mohan5/poppyville-studio (existing name retained).

## Owner direction
The owner wants to evolve the existing Poppyville production studio beyond children's family cartoons and create animated videos for a broad/general audience: narrated true stories, curious facts, science, engineering, history, technology, puzzles, quizzes and explainers. Keep the repository name unchanged. YouTube channel name/branding is a separate future owner decision and must not be changed automatically.

## Product architecture: content modes, not a destructive rewrite
Create a new first-class mode named `general_explainer` alongside the existing `kids_family` mode.
- Preserve all existing kid/family scripts, canon, safety rules, visual references and workflows.
- Do not mix Made for Kids and general-audience releases in the same publishing batch. Add explicit audience metadata per video and a manual owner check before publication.
- General-audience mode does not use Sophie/Oliver/Emma/Leo/Max/Charlie/Daisy unless the owner explicitly chooses to reuse any character. It should develop an original presenter/character/visual system separately.
- Maintain one common renderer interface, asset cache, audio mixer, captioning, QC, render manifest and approval gate. Content modes supply their own script schemas, audience checks, visual styles and packaging rules.
- Never copy the referenced channels' characters, plots, scripts, artwork, music, voice identities or distinctive visual assets. Learn only from high-level editorial structures, pacing, scene variety and explanatory clarity.

## General audience content pillars
1. Animated true stories and unusual historical events.
2. Science, technology, engineering, space, nature and "how it works".
3. Curiosity-led facts and counterintuitive explanations.
4. Visual quizzes, riddles, puzzles, spot-the-difference and prediction/reveal formats.
5. Practical explainers: money concepts, psychology, consumer technology, everyday mechanisms and misconceptions.
Use reliable sources for factual claims. Store citations/source URLs, access date, claim-to-source mapping and confidence in a research manifest. Distinguish established facts, uncertainty, disputed claims and dramatized reconstruction. No fabricated "true" stories or false facts for engagement.

## Audience and format metadata
- Each video declares `audience: general` and `made_for_kids_review: required`.
- Target a broad 13+ / adult-friendly audience without sexual, hateful, graphic or harmful content.
- Narrated English as the default, with optional future locale support.
- Shorts baseline: 9:16, 25–60 seconds, 1080x1920, 30 fps.
- Long-form explainer baseline: 16:9, 5–10 minutes as an initial test range; no assumption that any length automatically increases revenue.
- Quiz content must include an on-screen question, enough thinking time, an answer reveal, and an explanation; it must not falsely imply a valid interaction where none exists.

## Editorial blueprints
- True story: cold open/hook → verified context → key turning point → consequence → sourced close.
- How-it-works: curiosity question → real object/process → stepwise mechanism → visual proof/analogy → concise takeaway.
- Science/fact: counterintuitive hook → context → visual explanation → evidence/qualification → payoff.
- Quiz: clear question → rules → countdown/thinking pause → answer → short explanation. Never invent a factual answer.
- Historical reconstruction: date/place/context → competing perspectives where relevant → visual reenactment clearly identified as illustrative → sourced outcome.
These are flexible editorial patterns, not rigid templates. Do not mass-produce near-identical videos with only nouns swapped.

## Visual system
Create an original visual identity inspired by the broad idea of illustrated characters staged in dimensional environments, not any one creator's exact look:
- expressive original 2D/2.5D presenter/characters composited into layered 3D-like or illustrated environments;
- occasional diagrammatic/cutaway 3D for science and engineering;
- strong camera language: wide/medium/close, reaction inserts, tracking and purposeful pans;
- props and diagrams must demonstrate the spoken idea;
- consistent character sheets, palettes, environment kits and typography;
- story/fact videos should use scenes and actions, not a static talking head over a background;
- use an alternate visual treatment when a diagram/real object/archival source is more suitable than a character scene.

## Technical architecture
Create provider-neutral interfaces:
- `ResearchProvider`: source search/retrieval; persist a cited research dossier.
- `ScriptPlanner`: mode-specific outline and structured beat sheet.
- `VisualAssetProvider`: approved local or cloud asset production; provider must be explicitly enabled.
- `VoiceProvider`: local or explicitly approved remote TTS.
- `AnimationBackend`: Remotion/React for composited animated scenes; Manim for mathematical/scientific diagram sequences; Blender optional for complex 3D cutaways; existing HyperFrames pipeline retained as legacy backend until parity tests pass.
- `CaptionProvider`: generate captions from approved script/timing; optional Whisper transcription for alignment/verification.
- `RenderBackend`: FFmpeg/Remotion/Manim/Blender as appropriate.
- All network/cloud providers are disabled by default. Require explicit owner approval for paid credits, uploading project/private assets, subscriptions or remote rendering. Never store API keys in Git.
- Keep local/offline options where possible. Test all required runtimes on Windows before deciding the default backend. The owner's laptop is 8 GB RAM with unknown GPU, so no heavy local video diffusion/model requirement.

## Reusable open-source candidates — evaluate, do not blindly vendor
1. `lubomier/explainer-video-skill` (MIT): https://github.com/lubomier/explainer-video-skill
   - Good reference for Remotion storyboard-to-scenes workflow, character pose assets, parallax, mouth envelopes/lip-sync timing, audio ducking, selective voice regeneration and audio QC.
   - It supports optional provider adapters; do not enable Gemini/ElevenLabs adapters without approval. Its own README states the free path can use SVG scenes and edge-tts but is schematic.
   - Recommended: adapt its architecture and test harness, not copy unreviewed assets/scripts wholesale.
2. `ManimCommunity/manim` (MIT): https://github.com/ManimCommunity/manim
   - Established Python engine for mathematically precise diagrams and scientific explanations. Add as optional backend for selected shots, not the only renderer.
   - Python >=3.11 in current project metadata. Heavy dependencies and render time require a Windows feasibility check.
3. `kaomei/stickman-video-director` (MIT): https://github.com/kaomei/stickman-video-director
   - Broad storyboard/agent workflow and many visual style references. README describes separate model-engine and code-engine approaches.
   - Use only as an architecture/pacing research reference. Do not import its channel style wholesale; avoid optional paid/video model partner APIs. Require security/dependency review before any install.
4. `pandeymynk/hybrid-3d-explainer-shorts` (MIT): https://github.com/pandeymynk/hybrid-3d-explainer-shorts
   - Useful for object hook → Blender cutaway → payoff pacing and beat-synchronised render workflow. Its Blender and voice-cloning requirements are not automatically suitable for this Windows laptop; do not copy voice cloning.
5. `m1guelpf/auto-subtitle` (MIT): https://github.com/m1guelpf/auto-subtitle
   - Whisper/FFmpeg caption reference. It is an older repo and needs dependency/security/current-compatibility assessment before adoption. Prefer script-timed captions first, then evaluate current Whisper alignment tooling.

## Implementation plan
Milestone 0 — protect current work:
- Do not edit `main`; work on a dedicated feature branch created from current PR head.
- Preserve current `feature/daily-local-production` and draft PR #2 for its existing scope.
- Create a dedicated `feature/general-audience-mode` branch and PR.
- Ensure all new general-audience folders/config/tests are additive and namespaced. No renaming the GitHub repository.

Milestone 1 — design and schema:
- Add `config/content-modes.json` with kids_family and general_explainer modes.
- Add general-audience story schema, editorial rules, source/research manifest and quiz schema.
- Add mode router and validators. Tests must prove old kid/family validation remains unchanged.
- Add a research dossier format: claim ID, claim, source URL, publisher, date, access date, evidence quote/snippet, reliability note, uncertainty and usage rights.

Milestone 2 — renderer evaluation:
- Build a small Remotion proof-of-concept on its own branch using one sample 30-second explainer.
- Compare it with existing HyperFrames output using the same script/shot timings. Keep whichever meets visual quality, reliability and performance requirements.
- Add optional Manim scene backend for equations, charts, mechanisms and scientific diagrams.
- Test draft preview, full render, caching/selective rerender and Windows installation steps.
- Do not enable a remote paid image/video/voice provider.

Milestone 3 — first content formats:
- One 30–45 sec original true-story Short (all claims sourced).
- One 30–45 sec "how it works" science/engineering Short with an accurate diagram.
- One quiz Short with countdown, answer and explanation.
- A longer 5–8 minute explainer pilot only after short-form pipeline QC is reliable.
- Ask owner to review all scripts/storyboards/previews and the final MP4s.

Milestone 4 — analytics and improvement:
- Track impressions, viewed-vs-swiped-away, average view duration, retention curve, completion, replays, subscribers per 1,000 views, returning viewers, watch hours and revenue/RPM once eligible.
- Compare formats after a meaningful sample, not one viral/outlier upload. Do not promise guaranteed views, virality or earnings.
- Create a monetization model using actual channel analytics and country mix, not generic RPM claims.

## Non-negotiable controls
- No public upload, scheduling, channel rename, new channel creation or visibility change without explicit owner approval.
- No paid service, credits, cloud rendering, provider connection or purchase without explicit owner approval.
- No publishing of factual claims without recorded sources and a human review.
- No sensational fabricated content, fake quotes, misleading titles/thumbnails, impersonation or copied creators' output.
- Generated MP4/WAV/cache/model binaries stay out of Git. Store code, schemas, small research manifests and tests only.
- Keep publishing authorization separate from render readiness. READY_FOR_OWNER_REVIEW is not approval to publish.

## First implementation objective
Before any full migration, deliver an additive general-audience mode specification and a Remotion/Manim feasibility spike. Keep the current children’s mode and draft PR #2 intact. Do not merge either branch automatically.
