---
name: poppy-review
description: Run an independent quality, security, fact-sourcing, safety and project-rules review of Poppyville changes before commit.
---

# Poppyville independent review

When invoked:

1. Inspect the current diff and relevant surrounding code.
2. Read the applicable project rules.
3. Ask the `code-reviewer` subagent to conduct an independent read-only review.
4. Check test coverage and run relevant tests when permitted and useful.
5. Report findings by severity, with file/line references and recommended fixes.
6. Do not silently fix findings; present them to the main session for action.
7. Explicitly verify that no code bypasses owner approval, enables autonomous episode generation, publishes content, or spends money without permission.
8. State what was and was not verified.
