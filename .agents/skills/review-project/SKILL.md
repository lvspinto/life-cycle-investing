---
name: review-project
description: Review Python code quality, economic consistency, file organization, and harness, context, and prompt engineering practices. Use when a review is requested or a milestone review is authorized.
---

# Project review

By default, diagnose and recommend only; do not edit or move files without approval. Do not run destructive commands, install tools, or send data externally.

## Procedure
1. Read AGENTS.md, README.md, docs/model.md, docs/roadmap.md, and docs/engineering.md. Inspect the file tree, code, tests, configuration, and Git status. Exclude the virtual environment, secrets, and private data. Identify the current scope and latest review.
2. Software design: assess principles inspired by ArjanCodes (cohesion, coupling, responsibilities, composition, simplicity, type hints, testability). Also use the Kempner Institute references in docs/engineering.md. Assess Functional Core, Imperative Shell, purity of calculation functions, and isolation of external effects. Check whether main.py orchestrates execution appropriately and remains the right entry point. Do not recommend abstractions without demonstrated need. Assess whether functions, classes, and dataclasses are used appropriately, or whether the design is unnecessarily biased toward a particular programming paradigm. Identify both unnecessary classes and cases where a class would improve encapsulation, invariants, or clarity.
3. Economic consistency: compare code with equations, assumptions, units, constraints, terminal conditions, and edge cases. Identify discrepancies without silently changing the model.
4. Harness engineering: assess tests, reference solutions, reproducible commands, environment, dependencies, permissions, security, Git, and feedback mechanisms. Run existing tests if safe and available; record what was not tested. Suggest automation only when benefits justify maintenance.
5. Context engineering: check whether instructions, documentation, decisions, and references are current, clear, and appropriately located; identify duplication and missing context. Assess whether files or directories should be created, split, consolidated, or removed.
6. Prompt engineering: examine persistent instructions and interaction examples that are actually available. Identify ambiguities, missing acceptance criteria, and repetitive requests. Do not claim access to unavailable conversations. Propose improved prompt examples when useful.
7. Skills and tools: assess whether repeated tasks justify skills; whether existing skills are clear, actionable, and nonduplicative; and whether tools, MCP, subagents, or CI would solve a concrete problem. Also consider removing complexity.
8. Prioritize findings by impact and effort. Distinguish observed flaws from hypothetical risks. Recommend the smallest sufficient change; if the structure is adequate, recommend keeping it.

## Deliverable
Provide a brief report in Portuguese: scope and checks performed; what works; findings with evidence (file/line when possible), impact, effort, and proposed changes; up to three priorities; decisions requiring approval; limitations. Suggest the next review trigger. After approval, implement in small steps and update the review log in the roadmap in English, without adding unapproved milestones. Without approval, do not modify the project.
