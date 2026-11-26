# Roadmap

Record only milestones approved by the user. Do not anticipate future milestones. Complete the current milestone and discuss next steps before expanding the model.

## Milestone 1 — Deterministic consumption with a fixed horizon (implemented and reviewed; Git inspection deferred)
- [ ] Inspect the existing `main.py`, virtual environment, and Git configuration.
- [x] Understand and verify the derivation in `model.md` with the user.
- [x] Implement the analytical solution and wealth trajectory using synthetic data.
- [x] Validate edge cases and the budget constraint; create and run automated tests from this milestone onward.
- [x] Display results and consumption/wealth plots if useful. The first increment used text output; a two-panel Matplotlib chart was added on 2026-11-26 with user approval.
- [x] Review economic results and assess whether a structural review is needed.

Completion criteria: run through `main.py`, reproduce the analytical solution, pass tests, and explain limitations.

Implementation status (2026-11-25): seven `unittest` tests passed and the synthetic example ran successfully under Python 3.12.3. The constant-consumption example produces approximately BRL 49,533.26 annually from BRL 1,000,000 over 30 withdrawals. The entry point and virtual environment were inspected, but `git status` did not recognize a valid repository; Git configuration remains unresolved. Economic results remain available for discussion with the user.

Review conclusion (2026-11-26): two calculation functions and a small orchestration function fit in `main.py`; a separate test file is sufficient. The full review found no need for a structural change. The current growing-consumption example and the original constant-consumption benchmark are distinguished in `model.md`. Git inspection remains deferred at the user's request.

Approved plotting follow-up (2026-11-26): installed Matplotlib and recorded its version in `requirements.txt`. Added `plot_paths` in `main.py` to present consumption and wealth on separate monetary scales with a shared yearly axis; `main()` saves `retirement_paths.png` and requests display after printing the calculations. The user-adjusted example uses r = (0.10 - 0.04) * (1 - 0.15) = 0.051; its regression expectations and documentation were updated, preserving the existing parameters and calculation functions. The earlier 6.8% example remains a historical review result below. A plotting function alongside the calculation functions is sufficient; no file reorganization is needed.

Plotting validation: all twelve tests passed with `MPLBACKEND=Agg`, including time-index checks for one and multiple withdrawals and rejection of inconsistent path lengths. The full entry point generated a PNG that was visually inspected. The first and last withdrawals are approximately BRL 61,389.41 and BRL 64,649.08, with an absolute terminal residual below BRL 1e-8. Interactive window display was not verified in the headless environment.

Approved documentation organization (2026-11-26): the README presents the CGM inspiration and a concise formulation of the implemented consumption problem. The full economic specification remains in `docs/model.md`. Engineering references were moved to `docs/engineering.md`, with navigation from the README, `AGENTS.md`, and the review skill. Unused CGMPortfolio/HARK references were removed from the README. This documentation change introduces no new milestone or economic assumption.

## Review log
### 2026-11-26 — Milestone 1
- Scope: economic consistency, analytical benchmarks, software design, numerical behavior, tests, reproducibility, file organization, persistent instructions, and the review skill. No economic error was found in the reviewed examples; retain the current functions and file structure.
- Findings: Git was unavailable in the review environment; automated coverage was missing for the withdrawal tolerance boundary and the active `main()` example; the distinction between illustrative scenarios and the full parameter reference needed documentation.
- Accepted and implemented: priorities 2 and 3. Added three regression tests for the tolerance boundary and the actual `main()` consumption path, documented both scenarios and test tolerances, completed the Bagliano, Fugazza, and Nicodano (2020) reference, and clarified the source location in the code comment. Economic assumptions and calculation logic were preserved.
- Deferred: priority 1 (Git inspection), explicitly deferred by the user for a subsequent discussion. No new milestone, dependency, or structural change was introduced.
- Validation: `.venv/bin/python -B -m unittest -v` passed all ten tests under Python 3.12.3; `.venv/bin/python -B main.py` ran successfully. The current example retains approximately BRL 70,336.09 for the first withdrawal and BRL 81,295.15 for the last, with a terminal residual below BRL 1e-8 in absolute value.
- Next review trigger: before a major economic extension or at the end of the next approved milestone.
