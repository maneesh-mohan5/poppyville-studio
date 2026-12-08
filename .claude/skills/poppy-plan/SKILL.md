---
name: poppy-plan
description: Plan a Poppyville feature before implementation. Use for new features, architectural changes, integrations, or complex bug fixes.
---

# Poppyville feature planning

When invoked:

1. Read the root `CLAUDE.md`, `README.md`, and relevant project status/docs.
2. Inspect the actual code and tests before proposing changes.
3. For architecture-level or ambiguous decisions, ask the `architecture-advisor` subagent for a read-only second opinion.
4. Produce a concise implementation plan:
   - goal and non-goals
   - existing components to reuse
   - files/modules to change
   - implementation steps
   - risks and safeguards
   - tests and acceptance criteria
   - cost or external-service implications
5. Separate facts observed in the repository from assumptions.
6. Do not edit files during planning unless the user explicitly asks to proceed with implementation.
7. Flag any action requiring owner approval, especially spending, external API use, uploading or publishing.
