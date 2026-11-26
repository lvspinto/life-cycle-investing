# Economic model — approved initial version

The formulation and analytical implementation approach were approved on 2026-11-25.

## Scope
A deterministic retirement consumption problem inspired by the intertemporal structure of CGM, without replicating the full paper. One representative household, available liquid wealth, no external income, a known finite horizon, constant real return, no taxes, costs, or bequest motive. Withdrawals occur at the beginning of each year. All amounts are expressed in Brazilian reais at constant purchasing power.

## Formulation
For t = 0,...,T-1, choose C_t to maximize

$$\sum_{t=0}^{T-1}\beta^t u(C_t),\qquad u(C)=\frac{C^{1-\gamma}}{1-\gamma}$$

For gamma = 1, use u(C) = log(C). Assume gamma > 0, 0 < beta <= 1, W_0 > 0, T is a positive integer, and r > -1.

$$W_{t+1}=(W_t-C_t)(1+r),\qquad 0<C_t\le W_t,\qquad W_T=0.$$

W_t is wealth before withdrawal; C_t is annual consumption; r is the real return; beta is the intertemporal discount factor; gamma is relative risk aversion under CRRA utility (`risk_aversion` in code); T is the number of withdrawals. In this deterministic model, gamma controls intertemporal consumption smoothing, with elasticity of intertemporal substitution equal to 1/gamma. The terminal condition follows from increasing utility and the absence of a bequest motive.

## Analytical benchmark
From the Euler equation, for an interior solution:

$$C_{t+1}/C_t=g=[\beta(1+r)]^{1/\gamma}.$$

The present-value budget constraint implies

$$C_0=\frac{W_0}{\sum_{t=0}^{T-1}(g/(1+r))^t},\qquad C_t=C_0g^t.$$

Consumption is constant when beta(1+r)=1. In this case, for nonzero r:

$$C_0=\frac{W_0 r}{(1+r)[1-(1+r)^{-T}]}.$$

For r=0 and constant consumption, C_0=W_0/T. Using the sum directly is a simple alternative that avoids singularities in the closed-form expression.

## Illustrative scenarios
The current `main()` example uses W_0 = BRL 1,000,000, T = 30, r = (0.10 - 0.04) * (1 - 0.15) = 0.051, beta = 0.96, and gamma = 5. The nominal return, inflation, and tax-rate inputs are synthetic; their conversion to r is an illustrative approximation, not an explicit tax model. The consumption problem still uses a fixed real return. Since beta(1+r) = 1.00896 > 1, optimal consumption grows from approximately BRL 61,389.41 at t=0 to BRL 64,649.08 at t=29. The reference for beta = 0.96 is Bagliano, Fugazza, and Nicodano (2020), Table 1 and footnote 4; see the full citation in the [README](../README.md#academic-references).

The original constant-consumption benchmark uses the same wealth and horizon, r = 0.03, and beta = 1/(1+r). It yields approximately BRL 49,533.26 per withdrawal for any gamma > 0. This is the scenario recorded in the roadmap's 2026-11-25 implementation status. Both scenarios use synthetic inputs; neither is a household calibration or a replication of a cited paper.

## Initial validation
Check T=1, r=0 and beta=1, constant consumption when beta(1+r)=1 (within the parameter domain), growth consistent with the Euler equation, present value of withdrawals equal to W_0, nonnegative wealth, and approximately zero terminal wealth. Use explicit numerical tolerances. Validate invalid inputs.

## Implementation
`optimal_consumption` in `main.py` evaluates the analytical solution using a finite sum with `math.fsum`. `wealth_trajectory` independently applies the budget recurrence. Both functions return data without external effects and use only the Python standard library. No numerical optimizer is needed.

`plot_paths` builds a Matplotlib figure from the calculated paths, with separate consumption and wealth panels sharing the time axis. Consumption has T observations at t=0,...,T-1; wealth has T+1 observations at t=0,...,T, including the terminal residual. `main()` orchestrates the example, prints the results, saves `retirement_paths.png`, and requests interactive display. Plotting does not change the calculation functions or their results. Matplotlib is recorded in `requirements.txt`.

Tests use absolute tolerances of BRL 1e-8 for budget and terminal residuals in BRL 1,000 examples and the current BRL 1,000,000 example. The latter test runs `main()` and checks the consumption path actually passed to the wealth calculation. The trajectory permits withdrawal roundoff up to 1e-10 times initial wealth and retains the resulting residual. Boundary tests accept a withdrawal at this limit and reject the next representable float above it. This tolerance is numerical, not permission for economic borrowing. Inputs must be finite and satisfy the parameter domain; calculations that overflow or produce nonpositive or nonfinite consumption raise `ValueError`.

## Limitations
A fixed horizon and certain returns do not represent longevity risk, unexpected inflation, sequence-of-returns risk, or extraordinary expenses. The model does not determine a safe withdrawal amount for real-world use. For a couple, joint survival and expenses following the death of one spouse are relevant limitations of the current simplification. Do not calibrate household-specific parameters without approval. Consult the original papers before attributing specific assumptions to their authors.
