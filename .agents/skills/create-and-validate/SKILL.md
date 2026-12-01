---
name: create-and-validate
description: Create a test program for a SlopLang feature and validate the project: use the create-test-program skill, then the validate skill.
---

# Create and Validate

Given a language feature, work through these skills in order:

1. Load and follow the `create-test-program` skill: it reads `docs/spec.md`, writes the example in `examples/`, and adds the exact-output test in `tests/test_example_outputs.py`.
2. Load and follow the `validate` skill: it runs the tests, formatting check, linter, and type checker.

Report the example's actual output and each validation result. If a check fails, report the failure before proposing fixes.
