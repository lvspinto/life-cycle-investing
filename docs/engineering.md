# Engineering notes

These notes explain the development principles and supporting references used in this project. Working instructions are maintained in [AGENTS.md](../AGENTS.md), and the review procedure is maintained in the [project review skill](../.agents/skills/review-project/SKILL.md).

## Design and verification

Keep the implementation proportional to the approved economic problem. Pure functions perform economic calculations; `main()` orchestrates execution, printing, and chart output. A plotting function handles figure construction separately from the calculations. The current implementation fits in `main.py` with a separate test file; extract modules or introduce classes only when there is a demonstrated benefit.

Use analytical solutions as benchmarks and test economic invariants, input constraints, and numerical tolerances. Record decisions and validation outcomes in the [roadmap](roadmap.md), keeping the [economic specification](model.md) authoritative for the model. The README presents a concise formulation for readers; keep it consistent with the specification when the model changes.

## Supporting references

- [ArjanCodes — Organizing Python Code with Packages and Modules](https://www.arjancodes.com/blog/organizing-python-code-with-packages-and-modules/): informs decisions about cohesion, coupling, and file boundaries. Use it as guidance when evaluating structure, without introducing packages or patterns before they are useful.
- [Kempner Institute — Software Design Principles](https://handbook.eng.kempnerinstitute.harvard.edu/s2_swe_for_research/software_design_principles.html): supports reviews of simplicity, separation of concerns, testability, and maintainability in research software.
- [Kempner Institute — Coding Agent Skills](https://handbook.eng.kempnerinstitute.harvard.edu/s2_swe_for_research/coding_agent_skills.html): provides context for keeping repeated agent workflows in focused, actionable skills. The project uses a dedicated review skill.
- [OpenAI — Harness engineering](https://openai.com/index/harness-engineering/): informs the use of repository-local context, reproducible verification commands, and feedback from tests and reviews. Apply practices appropriate to this project's size and collaborative workflow.
