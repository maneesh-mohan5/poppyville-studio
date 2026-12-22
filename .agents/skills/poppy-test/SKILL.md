---
name: poppy-test
description: Run the Poppyville test workflow, diagnose failures, and report verified results.
---

# Poppyville test workflow

When invoked:

1. Inspect the repository to identify its actual language, test framework and documented test commands.
2. Do not assume commands or test counts from historical reports.
3. Run focused tests for the changed area first.
4. If appropriate, run the complete test suite.
5. For failures, capture the exact failing test and relevant error; do not mask or weaken assertions to force a pass.
6. Use the `test-engineer` subagent for independent test design or diagnosis when helpful.
7. Report exact commands, pass/fail counts and any skipped tests.
8. Never claim unrun tests passed.
