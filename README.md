# Life-cycle investing

A research-oriented Python project inspired by Cocco, Gomes, and Maenhout (2005), *Consumption and Portfolio Choice over the Life Cycle* (CGM). It explores household consumption and investment decisions over the life cycle through transparent economic assumptions, analytical benchmarks, and automated tests.

## Initial use case
The initial scope is a deterministic retirement consumption model with a fixed planning horizon, constant real investment returns, and no external income. The analytical solution and wealth trajectory are implemented with automated checks against analytical benchmarks and budget invariants. This is not a validated financial advisory tool.

## Basic model

For years $t=0,\ldots,T-1$, the household chooses annual consumption to maximize discounted utility:

$$
\max_{\{C_t\}_{t=0}^{T-1}} \sum_{t=0}^{T-1} \beta^t u(C_t),
\qquad
u(C)=\begin{cases}
\dfrac{C^{1-\gamma}}{1-\gamma}, & \gamma\ne1,\\
\log C, & \gamma=1.
\end{cases}
$$

Withdrawals occur at the beginning of each year, subject to:

$$
W_{t+1}=(W_t-C_t)(1+r),\qquad 0<C_t\le W_t,\qquad W_T=0.
$$

Here $W_t$ is wealth before withdrawal, $C_t$ is annual consumption, $r$ is the constant real return, $\beta$ is the discount factor, and $\gamma$ controls consumption smoothing through an elasticity of intertemporal substitution of $1/\gamma$. The parameter domain is $W_0>0$, $T$ a positive integer, $r>-1$, $0<\beta\le1$, and $\gamma>0$.

The household has a known horizon, no external income, and no bequest motive; the model excludes uncertainty, taxes, and transaction costs. No tax is deducted from investment returns or withdrawals, so each withdrawal is entirely available for consumption. Monetary values are in constant BRL. See [the full economic specification](docs/model.md) for the derivation, analytical solution, validation criteria, and limitations.

## Example output

![Real and nominal retirement consumption and wealth over 30 years](docs/images/retirement_paths_example.png)

Synthetic example: initial wealth of BRL 1,000,000, 30 beginning-of-year withdrawals, a nominal return of 10%, annual inflation of 4%, gamma = 5, and beta = 1 / (1 + r). The exact inflation adjustment gives a real return r of approximately 5.7692%; see [the conversion formula](docs/model.md#nominal-presentation). Taxes are excluded. Real consumption is constant; nominal consumption rises with inflation. These inputs are illustrative, not a household calibration.

This image is a saved documentation example and does not update when the exploratory parameters in `main()` change. To refresh it intentionally, set the parameters for the desired synthetic example in `main()`, run the program, copy `retirement_paths.png` to `docs/images/retirement_paths_example.png`, and update this caption to match. The generated root-level PNG remains ignored by Git.

## Run and validate
Install the plotting dependency in the project virtual environment with `.venv/bin/python -m pip install -r requirements.txt`. Run `.venv/bin/python main.py` for a synthetic example with beginning-of-year withdrawals. It prints the results, saves `retirement_paths.png` in the current working directory (overwriting the previous chart), and displays the figure when an interactive graphics backend is available. Close the figure window to finish execution. Economic calculations use the Python standard library; plotting uses Matplotlib. The project has been checked under Python 3.12.3.

Run `.venv/bin/python -m unittest -v` for the automated tests. For an environment without a graphical display, use `MPLBACKEND=Agg .venv/bin/python main.py` to generate the PNG, or `MPLBACKEND=Agg .venv/bin/python -m unittest -v` to run tests. This backend renders files without opening a window.

Tests use fixed synthetic inputs defined in `test_main.py`, independently of the exploratory parameters selected in `main()`.

The entry point runs a synthetic example using the parameters defined in `main()`. Adjust these parameters to explore consumption and wealth trajectories. These illustrative inputs are not a household calibration. Floating-point terminal residuals are retained rather than forced to zero; extreme parameters outside numerical limits raise an error.

The chart has four panels with independent monetary scales and a shared yearly time axis. The left column shows real values in constant BRL; the right shows nominal values in current BRL. Annual consumption is on the top row at t=0,...,T-1; opening wealth and terminal wealth are on the bottom row at t=0,...,T. Nominal amounts equal real amounts multiplied by `(1 + inflation) ** t`, using the constant annual inflation defined in `main()`. The table prints `Real Wealth` (before each withdrawal), `Real Consumption`, and `Nominal Consumption`. The terminal point is retained, including any floating-point residual; no consumption observation is added at t=T. The illustrative scenarios are documented in [the model specification](docs/model.md#illustrative-scenarios).

## Organization
- `main.py`: application entry point. Run `python main.py` from the repository root using the project virtual environment.
- `requirements.txt`: direct plotting dependency and its tested version.
- `papers/`: local academic references.
- `docs/model.md`: current economic specification.
- `docs/roadmap.md`: approved milestone, completion criteria, and review log.
- `docs/images/`: saved example figures displayed in this README.
- `AGENTS.md`: persistent instructions for coding agents.
- `.agents/skills/review-project/SKILL.md`: project review procedure.

## Academic references
Cocco, Gomes, and Maenhout (2005), *Consumption and Portfolio Choice over the Life Cycle*; Choi, Liu, and Liu (2025), *Practical Finance: An Approximate Solution to Lifecycle Portfolio Choice*. Keep local PDFs in `papers/`. The first prototype is a simplified retirement consumption problem, not a full replication of either paper.

Bagliano, Fabio C., Carolina Fugazza, and Giovanna Nicodano (2020), [*Life-Cycle Welfare Losses from Rules-of-Thumb Asset Allocation*](https://www.carloalberto.org/wp-content/uploads/2020/09/no.616.pdf), Carlo Alberto Notebooks No. 616, September 2020. Table 1 (printed page 6) and footnote 4 (printed page 7) report an annual discount factor of 0.96, with Cocco, Gomes, and Maenhout (2005) cited as its source. This supports the parameter attribution in the example; it does not calibrate the current household or imply that the models share all assumptions.

## Privacy
Use synthetic data in examples and tests. Do not publish private household financial data, secrets, or PDFs without checking redistribution rights. Check `.gitignore` before tracking files. Before publishing, inspect the Git history as well as the working tree.
