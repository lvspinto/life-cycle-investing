# Life-cycle investing

A research-oriented Python project inspired by Cocco, Gomes, and Maenhout (2005), *Consumption and Portfolio Choice over the Life Cycle* (CGM). It explores household consumption and investment decisions over the life cycle through transparent economic assumptions, analytical benchmarks, and automated tests.

## Initial use case
The model covers deterministic retirement consumption with a fixed planning horizon, constant real investment returns, and optional inflation-indexed income. Automated tests check the analytical solution and wealth trajectory against benchmarks and budget invariants. This is not a validated financial advisory tool.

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

The household receives income and then consumes at the beginning of each year, subject to:

$$
W_{t+1}=(W_t+Y-C_t)(1+r),\qquad 0<C_t\le W_t+Y,\qquad W_T=0.
$$

Here $W_t$ is wealth before income is received, $Y$ is constant real annual income, $C_t$ is annual consumption, $r$ is the constant real return, and $\beta$ is the discount factor. The elasticity of intertemporal substitution is $1/\gamma$. Initial wealth and income must be nonnegative, with at least one positive. The horizon $T$ is a positive integer, $r>-1$, $0<\beta\le1$, and $\gamma>0$.

The model assumes a known horizon and excludes uncertainty, taxes, transaction costs, and a bequest motive. Calculations use constant BRL. See [the full economic specification](docs/model.md) for the derivation, analytical solution, validation criteria, and limitations.

## Example output

![Real and nominal retirement consumption and wealth over 30 years](docs/images/retirement_paths_example.png)

Synthetic example with zero recurring income, initial wealth of BRL 1,000,000, 30 years of consumption, a nominal return of 10%, annual inflation of 4%, gamma = 5, and beta = 1 / (1 + r). The exact inflation adjustment gives a real return of approximately 5.7692%. Real consumption is constant and nominal consumption rises with inflation. See [the conversion formula](docs/model.md#nominal-presentation).

This image is a saved documentation example and does not update when the exploratory parameters in `main()` change. To refresh it intentionally, set the parameters for the desired synthetic example in `main()`, run the program, copy `retirement_paths.png` to `docs/images/retirement_paths_example.png`, and update this caption to match. The generated root-level PNG remains ignored by Git.

## Run and validate
Install the plotting dependency in the project virtual environment with `.venv/bin/python -m pip install -r requirements.txt`. Run `.venv/bin/python main.py` for a synthetic retirement example. It prints the results, saves `retirement_paths.png` in the current working directory (overwriting the previous chart), and displays the figure when an interactive graphics backend is available. Close the figure window to finish execution. Economic calculations use the Python standard library, and plotting uses Matplotlib. The project has been checked under Python 3.12.3.

Run `.venv/bin/python -m unittest -v` for the automated tests. For an environment without a graphical display, use `MPLBACKEND=Agg .venv/bin/python main.py` to generate the PNG, or `MPLBACKEND=Agg .venv/bin/python -m unittest -v` to run tests. This backend renders files without opening a window.

Tests use fixed synthetic inputs defined in `test_main.py`, independently of the exploratory parameters selected in `main()`.

Set `annual_income` in `main()` to the first year's total income in BRL. Subsequent nominal payments adjust with inflation. Use `0.0` to run the model without income. Adjust the other parameters in `main()` to explore consumption and wealth trajectories. The program retains floating-point terminal residuals and raises an error for parameters outside numerical limits.

The chart has four panels with independent monetary scales and a shared yearly time axis. The left column shows constant BRL and the right shows current BRL. Annual consumption occupies the top row at t=0,...,T-1. Opening wealth and terminal wealth occupy the bottom row at t=0,...,T. Nominal amounts equal real amounts multiplied by `(1 + inflation) ** t`. The table shows opening wealth before each income payment, real and nominal consumption, and nominal income. See [the illustrative scenarios](docs/model.md#illustrative-scenarios).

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
