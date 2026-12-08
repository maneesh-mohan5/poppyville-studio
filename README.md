# Poppyville

**Every Day Has a Little Story!**

Original, English-language 3D-cartoon stories for children aged 2–8. Standalone vertical Shorts (9:16), typically 30–45 seconds, set in a warm everyday neighbourhood blending Indian and international family life.

## Creative canon

- Grounded family comedy, early learning, pets, school, chores, cooking, gardening and community.
- Polished, colourful 3D cartoon style; expressive movement and consistent character designs.
- Inclusive family roles. No fantasy setting, unsafe imitation or copied characters/stories/music.
- Production happens only when the owner requests it.

## Characters

| Name | Role | Age |
|---|---|---:|
| Oliver | Father, product designer | 36 |
| Emma | Mother, creative professional | 34 |
| Sophie | Daughter | 6 |
| Leo | Son | 4 |
| Max | Youngest son | 2 |
| Charlie | Family dog | — |
| Daisy | Family cat | — |

## Pilot slate

1. The Breakfast Mix-Up — 40 seconds
2. Charlie and the Muddy Garden — 42 seconds
3. Where Did the Five Apples Go? — 44 seconds

## Repository map

- `episodes/` — canonical episode sources
- `assets/` — character and media asset manifests
- `archive/` — episode packages, release records and QC templates
- `schemas/` — structured data contracts
- `publishing/` — future YouTube publishing integration
- `docs/` — workflow, safety and implementation notes

## Owner controls

- No autonomous episode generation or scheduled production.
- No paid APIs, credits, subscriptions or spending without explicit approval.
- No upload without approval of the exact final video.
- Default upload visibility is private; public release requires separate approval.
- Keep credentials out of Git. Use environment variables or a secrets manager.
- Treat content as Made for Kids and verify the channel/video audience settings.

## Current state

The repository contains project rules, workflow documentation, archive templates and a starter episode structure. The original project archive is available in the owner's ChatGPT Library but its source files have not yet been imported here. Historical test counts and feature claims remain unverified until that import is audited and tests are rerun.

**Next engineering gate:** import the original source, inspect it, reconcile legacy names, run the baseline tests, then implement local video assembly and QC. See [the roadmap](docs/implementation-roadmap.md).
