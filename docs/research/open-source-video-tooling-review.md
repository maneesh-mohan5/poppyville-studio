## Open-source repository evaluation for Poppyville

These projects were inspected as candidate references for the new general-audience animated explainer / quiz mode:

| Repository | Licence checked | Recommended use |
|---|---|---|
| https://github.com/lubomier/explainer-video-skill | MIT | Primary Remotion workflow reference: storyboard → staged scenes → assets → voices → animation → audio/video QC. Review and adapt architecture; do not blindly vendor files. |
| https://github.com/ManimCommunity/manim | MIT | Optional scientific/math diagram backend. Do not use for all character animation. |
| https://github.com/kaomei/stickman-video-director | MIT | Study agent workflow and variety of rendering approaches; do not imitate its output/style or enable paid model APIs. |
| https://github.com/pandeymynk/hybrid-3d-explainer-shorts | MIT | Study object-hook → Blender cutaway → payoff pacing. Do not adopt voice cloning; test Blender requirements on Windows first. |
| https://github.com/m1guelpf/auto-subtitle | MIT | Subtitle automation reference. Older dependency stack; security and compatibility review required before adoption. |

## Recommended integration sequence
1. Adapt the Remotion storyboard/scene/audio-QC architecture as the main POC. The repository describes a keyless schematic path based on SVG scenes and free edge-tts; paid adapters are optional and must remain off.
2. Use Manim as a separate per-shot renderer for mathematics, charts and scientific mechanisms.
3. Reuse existing Poppyville source research, script checks, render manifest and approval gate where they are mode-independent.
4. Keep quiz generator as a native content feature (question → thinking time → answer → explanation), not as a dependency on an unverified repo.
5. Before importing third-party source code, pin a commit, review all scripts and dependencies, scan for credential exfiltration/network calls and check transitive licence obligations. Keep upstream attribution and licence files.
6. Do not add the full third-party repos as Git submodules or copy in large binaries. Prefer small, reviewed adapters and pinned version metadata.

## Hardware and cost notes
- Manim's current project metadata requires Python >=3.11 and has a substantial rendering dependency set.
- Remotion requires Node.js and FFmpeg/FFprobe; the explainer skill reports Node 20+.
- Blender is optional for true 3D cutaways and may be slow on the recorded 8 GB RAM i5 laptop. Measure on a tiny scene before making it mandatory.
- Use only free/keyless local paths for first proof. Any paid API, credit, cloud render or remote asset upload needs explicit owner approval.

## Sources inspected
- https://github.com/lubomier/explainer-video-skill
- https://github.com/ManimCommunity/manim
- https://github.com/kaomei/stickman-video-director
- https://github.com/pandeymynk/hybrid-3d-explainer-shorts
- https://github.com/m1guelpf/auto-subtitle
