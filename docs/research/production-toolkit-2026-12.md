# Free production toolkit for the new format (researched 9 Dec 2026)

Everything here is free for a one-person commercial YouTube channel. Licences were checked on 9 Dec 2026;
re-check before upgrading a version. Pin code by commit in `scripts/third-party.lock` when it is installed.

## Already in the pipeline
| Tool | Licence | Job |
|---|---|---|
| HyperFrames (heygen-com/hyperframes) | Apache-2.0 | HTML + GSAP scenes rendered to MP4 on the laptop |
| GSAP (greensock/GSAP) | Standard "No Charge" licence: free, including commercial use and all plugins (MorphSVG, SplitText, MotionPath) | Character and camera animation inside HyperFrames |
| Kokoro TTS (hexgrad/kokoro) | Apache-2.0 weights | Narrator and role voices |
| ffmpeg | LGPL/GPL build | Mixing, loudness, assembly, QC |

## Add next (in this order)
| Tool | Licence | Job | Notes |
|---|---|---|---|
| [thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | MIT | Kokoro on Windows without PyTorch | Easier install than `kokoro` + espeak; model files from its `model-files-v1.0` release |
| [DanielSWolf/rhubarb-lip-sync](https://github.com/DanielSWolf/rhubarb-lip-sync) | MIT | Mouth shapes from the voice WAV | Draw mouths A–F (G, H, X optional) per role; feed the JSON cues to GSAP. Windows release zip; pin the version |
| [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | MIT | Method reference for 2D characters in lit three.js sets, numpy sound effects, frame QA | Already pinned. Study the method; never copy its look or reference frames |
| three.js (mrdoob/three.js) | MIT | Lit low-poly 3D sets behind the flat characters | Runs inside a HyperFrames scene |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | Word timestamps so captions match the real voice | Optional, after the first pilot |

## Free 3D set assets (CC0: commercial use, no credit needed)
| Source | Good for |
|---|---|
| [KayKit by Kay Lousberg](https://kaylousberg.itch.io) — City Builder Bits, Furniture Bits, Space Base Bits, Prototype Bits | streets, offices, rooms, space; free tier is CC0 |
| [Kenney](https://kenney.nl/assets) | city kit, furniture, vehicles, nature, space, UI and **audio packs** |
| [Quaternius](https://quaternius.com) | buildings, nature, animals, vehicles |
| [Poly Haven](https://polyhaven.com) | HDRI skies, textures |

Record every downloaded pack in `assets/sets/manifest.json` with its page URL and licence.

## Free sound (CC0 only)
Kenney audio packs; Freesound filtered to CC0 (`foley-add --licence CC0 --source <url>`); procedural sounds
from the pinned claude-animated-shorts method.

## Not used
Paid AI video generators, voice cloning, stock footage of real people, other channels' characters or frames,
Remotion (only needed if we adopt claude-animated-shorts as-is; free for up to 3 people).
