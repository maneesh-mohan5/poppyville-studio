# Poppyville Studio — Development Instructions

## Project purpose
Build and maintain Poppyville, an on-demand creative production workflow for original English-language animated stories for children aged 2–8.

## Non-negotiable owner controls
- Work only when the owner requests a specific task or episode.
- Never create or schedule autonomous daily episodes.
- Never publish, upload, schedule, or make content public without explicit owner approval for that action.
- No paid API calls, credits, subscriptions, purchases, or spending without explicit approval.
- Never expose API keys, OAuth tokens, passwords, or other secrets in source files, logs, commits, prompts, or chat.
- Do not modify any repository other than this Poppyville repository. In particular, do not touch the owner's Indian stock-market project.

## Brand and creative canon
- Brand: Poppyville
- Tagline: Every Day Has a Little Story!
- Audience: children aged 2–8
- Language: English
- Primary format: standalone 9:16 vertical Shorts, normally 30–45 seconds
- Setting: grounded everyday family and neighbourhood life, blending Indian and international everyday culture; no magical/fantasy setting.
- Tone: warm, funny, gentle, age-appropriate, inclusive and educational where appropriate.
- Keep parent roles balanced and avoid gender stereotypes.
- Stories, characters, music and visual expression must be original. References may inform broad quality and pacing only.

## Permanent character names
- Oliver — father, 36, product designer
- Emma — mother, 34, creative professional
- Sophie — daughter, 6
- Leo — son, 4
- Max — youngest son, 2
- Charlie — family dog
- Daisy — family cat

Use these names consistently in all new and revised scripts, data, prompts, subtitles, tests and documentation. When importing legacy files, identify and update old names carefully while preserving character traits, relationships and ages.

## Engineering workflow
1. Inspect existing files before changing them; preserve working functionality.
2. Establish the actual project structure and baseline test results before refactoring.
3. Make small, reviewable commits with descriptive messages.
4. Add or update tests for every behavior change.
5. Keep script creation, asset generation, review, approval and publishing as separate stages.
6. Make external operations opt-in, observable and reversible where possible.
7. Default upload workflows to dry-run and private visibility.
8. Validate metadata and audience settings before any YouTube operation.
9. Report what was changed, what was tested, and what remains unverified. Never claim a feature works without evidence.

## Child safety and platform handling
- Treat channel content as Made for Kids and apply the correct platform audience settings.
- Do not solicit personal information from children.
- Use licensed or original audio and assets.
- Never clone or imitate a real child's voice.
- Avoid unsafe instructions, dangerous imitation, frightening content, and inappropriate commercial pressure.

## Secrets and configuration
- Use environment variables or a suitable secrets manager.
- Commit only safe example configuration such as `.env.example` with placeholder values.
- Ensure real `.env` files, credentials and generated private assets are excluded from Git.
