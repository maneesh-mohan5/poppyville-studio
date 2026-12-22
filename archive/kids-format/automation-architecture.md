# Poppyville — Persistent Creative Automation Architecture

## Objective
Make Claude the continuity-aware production agent for one recurring cartoon series. Each new script and production package must build on established canon and prior approved work, not treat every request as a fresh show or reintroduce the family every time.

## Core modules

| Module | Responsibility | Persistent inputs/outputs |
|---|---|---|
| Series Bible | Canonical world, tone, audience, family relationships and recurring locations | bible/ |
| Character Bible | Stable personality, age, voice direction, appearance and behaviour | bible/characters/ |
| Style Reference Analyst | Extract broad style, staging, pacing, camera and animation principles from owner-supplied references | references/style/ and approved style guide |
| Trend Researcher | Find current safe topics, seasonal opportunities and format patterns; label evidence and dates | research/trends/ |
| Script Finder | Search approved scripts, ideas, story history and continuity to retrieve relevant precedents | stories/, episodes/, continuity index |
| Idea Evaluator | Score relevance, freshness, age fit, originality, production effort and continuity | stories/ideas/ |
| Script Generator | Draft original production-ready scripts using canon and prior scripts | scripts/ or canonical story directory |
| Continuity Manager | Track character knowledge, relationships, recurring props, locations, timeline and unresolved threads | continuity/ |
| Storyboard/Shot Planner | Convert approved scripts into scenes, shots, camera/action and asset requirements | storyboards/ |
| Asset & Animation Pipeline | Prepare prompts/assets, animation jobs, audio, edit and master render | assets/, production/ |
| QC Engine | Check continuity, child safety, originality, captions, sound and video technical properties | qc/ |
| YouTube Metadata Updater | Prepare platform metadata and validate audience/visibility fields | publishing/metadata/ |
| YouTube Uploader | Upload approved exact assets, verify processing and record IDs/status | publishing/records/ |

## Script generation sequence
1. Load canon and owner instructions.
2. Retrieve the latest continuity snapshot and last approved scripts.
3. Search for similar prior plots, character pairings, settings, jokes and learning objectives.
4. Gather relevant trend findings only if research is requested or the workflow is configured to refresh them.
5. Create an idea shortlist with source evidence, originality and safety notes.
6. Draft the selected story in the established world. Do not add a generic cast introduction.
7. Run automated and editorial checks.
8. Present draft and revision notes for approval.
9. On approval, freeze the script version and create its storyboard/shot list.
10. Update continuity only from the approved story outcome, never from an unapproved draft.

## Continuity data model
Every approved story should record:
- Stable story ID and script version.
- In-world date/order if relevant.
- Characters appearing and their current relationships/knowledge.
- Locations, recurring props and changed environment state.
- New facts introduced and existing facts referenced.
- Open threads and facts that must not be contradicted.
- Similarity/repetition report against previous stories.
- Owner approval status and timestamp.

A draft must not permanently alter canon. Rejected or superseded drafts remain in history but are excluded from canonical continuity.

## Trend research and script discovery
- Trend findings are signals, not automatic story instructions.
- Store source URL/name, observed date, topic, audience fit, safety review, originality notes and expiry.
- Prefer broad topics and familiar everyday situations; do not chase unsuitable trends.
- Script Finder searches internal approved content before proposing a repeat.
- Never reproduce another channel's scripts, characters, music or distinctive visual expression.

## YouTube workflow
1. Build metadata from the approved script and final master.
2. Validate title, description, tags, thumbnail, captions and Made for Kids audience flag.
3. Dry-run and show the exact asset, metadata and visibility.
4. Require explicit approval for the exact asset and upload action.
5. Upload privately by default using official YouTube APIs.
6. Verify video ID, processing status, audience flag and privacy status.
7. Require separate explicit approval for public visibility or scheduling.
8. Store immutable upload/audit records and prevent duplicate uploads.

## Security and spend
- Use OAuth with least privilege and secure token storage.
- Never put credentials in Git or logs.
- No paid generation or research provider without prior approval and a hard spend cap.
- No auto-recharge or unattended paid retries.
- Default all external operations to dry-run.

## Current implementation state
This document defines the target architecture. It is not a claim that all modules are implemented. Full source import and reference-video analysis remain prerequisites for a reliable implementation plan.
