# General-audience tooling integration decision

**Status:** initial additive integration on a clean branch; no renderer migration or third-party source vendoring has occurred.

## Existing project baseline

The current `main` branch is a Python package with no mandatory runtime dependencies. Its current production composition code writes HyperFrames HTML/GSAP scenes and explicitly labels placeholder character art as a technical test. The current script writer and story validator are children-focused. Therefore the general-audience mode must be isolated rather than changing the existing children's prompt or renderer in place.

## Selected references

| Project | Licence / terms | Decision |
|---|---|---|
| [explainer-video-skill](https://github.com/lubomier/explainer-video-skill) | MIT | Primary workflow reference for storyboard-to-scenes, parallax, voice timing, captions and audio QC. Adapt concepts; do not copy assets or install its optional provider adapters. |
| [Manim Community](https://github.com/ManimCommunity/manim) | MIT | Optional per-shot renderer for accurate mathematical and scientific diagrams. Not the default character animation engine. |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT | Candidate for a later small benchmark against the existing HyperFrames renderer. Not selected as a dependency yet. |
| [Remotion](https://www.remotion.dev/) | Remotion License (source-available; not MIT) | Use only through the explainer-skill reference for evaluation. Review current commercial terms before any adoption. |
| [Blender](https://www.blender.org/) | GPL-2.0-or-later | Optional future 3D cutaway tool; not a required dependency on the current 8 GB laptop. |

## Integration decisions

1. Preserve the existing HyperFrames renderer as the baseline.
2. Add a separate `general_explainer` mode registry entry; keep `kids_family` as the default.
3. Add a dedicated Claude Code skill for the general-audience editorial workflow.
4. Keep research provenance, source checks, human review and audience classification mandatory.
5. Benchmark candidate renderers with the same 30-second ballpoint-pen explainer before selecting a replacement.
6. Add optional Manim only after confirming Windows/Python compatibility and acceptable render performance.
7. Keep external providers, paid APIs, cloud rendering and asset uploads disabled.

## First implementation gate

Before changing production code, inspect the current validator, production runner, audio pipeline and tests locally. Then implement mode-aware schemas and validators in additive modules. The first renderer spike must be isolated and must not change the existing kids/family output. Do not claim the prototype is complete until a real MP4 has rendered and passed visual, audio and technical QC.

## Hardware and cost constraints

The recorded target laptop has 8 GB RAM and an Intel i5-9300H; GPU details are unconfirmed. Avoid diffusion video models and heavy parallel renders. Start with deterministic SVG/HTML/CSS scenes, low-resolution previews and sequential processing. No paid service or download is authorized by this plan.
