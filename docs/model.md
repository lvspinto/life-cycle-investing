# Economic model

The initial formulation and analytical approach were approved on 2026-11-25. The indexed income extension was approved on 2026-12-07.

## Scope
A deterministic retirement consumption problem inspired by the intertemporal structure of CGM. One representative household has liquid wealth, optional inflation-indexed income, a known finite horizon, and a constant real investment return. Taxes, transaction costs, and a bequest motive are excluded. Income and consumption occur at the beginning of each year, with income available before consumption. Calculations use Brazilian reais at constant purchasing power.

Taxes are excluded from investment returns, income, and withdrawals. The model tracks financial wealth and consumption directly. If income exceeds consumption, the surplus is invested. If consumption exceeds income, the difference is withdrawn from wealth.

## Formulation
For t = 0,...,T-1, choose C_t to maximize

$$\sum_{t=0}^{T-1}\beta^t u(C_t),\qquad u(C)=\frac{C^{1-\gamma}}{1-\gamma}$$

For gamma = 1, use u(C) = log(C). Assume gamma > 0, 0 < beta <= 1, T is a positive integer, and r > -1. Initial wealth and annual income are nonnegative, with at least one positive.

$$W_{t+1}=(W_t+Y-C_t)(1+r),\qquad 0<C_t\le W_t+Y,\qquad W_T=0.$$

$W_t$ is opening financial wealth before income, $Y$ is constant real annual income (`annual_income`), $C_t$ is consumption, and $r$ is the real return. The discount factor is $\beta$, $\gamma$ is relative risk aversion under CRRA utility (`risk_aversion`), and $T$ is the number of consumption years. In the deterministic case, $\gamma$ controls consumption smoothing through the elasticity of intertemporal substitution $1/\gamma$. The terminal condition follows from increasing utility and the absence of a bequest motive.

## Analytical benchmark
From the Euler equation, for an interior solution:

$$C_{t+1}/C_t=g=[\beta(1+r)]^{1/\gamma}.$$

When the no-borrowing constraint allows this growth path through the entire horizon, the present-value budget gives

$$C_0=\frac{W_0+Y\sum_{t=0}^{T-1}(1+r)^{-t}}{\sum_{t=0}^{T-1}(g/(1+r))^t},\qquad C_t=C_0g^t.$$

Consumption is constant when beta(1+r)=1. In this case, for nonzero r:

$$C_0=Y+\frac{W_0 r}{(1+r)[1-(1+r)^{-T}]}.$$

For r=0 and constant consumption, C_0=Y+W_0/T. Evaluating the finite sums directly also covers this case.

### When the borrowing constraint binds

At the start of a segment, let $W$ be opening wealth and measure $j$ from that year. If consumption grows at $g$ for the first $k$ years of the segment, its initial level cannot exceed

$$\frac{W+Y\sum_{j=0}^{k-1}(1+r)^{-j}}{\sum_{j=0}^{k-1}(g/(1+r))^j}.$$

The smallest bound over all remaining lengths determines the initial consumption and the end of the segment. All earlier budgets are feasible by construction, and wealth reaches zero at the selected endpoint. If years remain, start again with zero financial wealth and the next income payment. The Euler equation holds within each segment. At a binding boundary, the initial consumption scale for the next segment, rebased to the same starting year, can only increase. A lower scale would have made a longer prefix more restrictive. This gives the Euler inequality for the no-borrowing constraint. Concavity of utility and the linear budget make these conditions sufficient for optimality.

## Nominal presentation
The optimization uses constant purchasing power. Annual inflation pi > -1 defines a price index P_t = (1 + pi)^t with P_0 = 1. The first income payment equals `annual_income` in current BRL. Later payments are indexed along with the other amounts.

$$Y_t^{nominal}=Y(1+\pi)^t,\qquad C_t^{nominal}=C_t(1+\pi)^t,\qquad W_t^{nominal}=W_t(1+\pi)^t.$$

This conversion is applied after optimization. Nominal income, consumption, and wealth equal their real counterparts at t=0. Income and consumption end at t=T-1, while wealth includes t=T. The same price index applies to any terminal roundoff residual. Zero inflation leaves the paths unchanged, and negative inflation above -1 is supported.

For nominal return i > -1 and inflation pi > -1, the exact real return is:

$$r=\frac{1+i}{1+\pi}-1.$$

`main()` uses this formula without a tax adjustment. It ensures that (1+r)(1+pi) = 1+i, so the converted nominal paths satisfy the budget recurrence with the nominal-return input. With nominal return 10% and inflation 4%, the real return is approximately 5.7692%.

## Illustrative scenarios
These are fixed reference scenarios for validation. The exploratory parameters in `main()` may be changed independently within the model's parameter domain; the scenarios below do not describe whichever example is currently selected there.

A fixed regression scenario uses W_0 = BRL 1,000,000, T = 30, r = 0.051, beta = 0.96, and gamma = 5. Since beta(1+r) = 1.00896 > 1, optimal consumption grows from approximately BRL 61,389.41 at t=0 to BRL 64,649.08 at t=29. Tests supply these inputs directly to the calculation functions. The reference for beta = 0.96 is Bagliano, Fugazza, and Nicodano (2020), Table 1 and footnote 4; see the full citation in the [README](../README.md#academic-references).

The original constant-consumption benchmark uses the same wealth and horizon, r = 0.03, and beta = 1/(1+r). It yields approximately BRL 49,533.26 per withdrawal for any gamma > 0. This is the scenario recorded in the roadmap's 2026-11-25 implementation status. Both scenarios use synthetic inputs; neither is a household calibration or a replication of a cited paper.

The original benchmarks and the saved README example use zero income. A binding two-year example uses BRL 10 of starting wealth, BRL 40 of annual income, zero return, beta = 0.25, and log utility. The terminal budget alone gives BRL 72 and BRL 18 of consumption. The first year's resources cap spending at BRL 50, so the feasible optimum is BRL 50 and BRL 40.

## Validation
Tests cover the zero-income benchmarks, the annuity benchmark with income, the Euler equation when liquidity is available, binding budgets, saving an income surplus, the nominal budget recurrence, and invalid inputs. The present value of consumption equals opening wealth plus the present value of income. Wealth is nonnegative within roundoff tolerance and terminal wealth is approximately zero.

## Implementation
`optimal_consumption` finds the binding prefix for each segment and evaluates its budget using `math.fsum`. `wealth_trajectory` independently applies the budget recurrence. Both functions are pure and use only the Python standard library. Their keyword argument `annual_income` defaults to zero.

`nominal_trajectory` converts a real path to current BRL using constant annual inflation. Inputs must be finite, inflation must exceed -1, and numerically unrepresentable price levels or nominal values raise `ValueError`. `main()` converts income, consumption, and wealth and prints nominal income alongside real and nominal consumption and real opening wealth.

`plot_paths` receives all four paths and builds a two-by-two Matplotlib figure: real values on the left, nominal values on the right, consumption above wealth. Panels have independent monetary scales and share the time axis. Consumption has T observations at t=0,...,T-1; wealth has T+1 observations at t=0,...,T, including the terminal residual. `main()` orchestrates the example, prints the results, saves `retirement_paths.png`, and requests interactive display. Plotting does not change the calculation functions or their results. Matplotlib is recorded in `requirements.txt`.

Tests use fixed inputs in `test_main.py` and call calculation and plotting functions directly. Budget and terminal checks in the main benchmarks use an absolute tolerance of BRL 1e-8. The wealth recurrence permits consumption roundoff up to 1e-10 times the larger of initial wealth and annual income, retaining the resulting residual. After the first year, a positive return can compound roundoff in the recurrence. If the recurrence reports a shortfall above the tolerance, `wealth_trajectory` sums net cash flows to date in present value with `math.fsum`, then converts the balance back to the spending year's units and applies the same tolerance. Inputs must be finite and satisfy the parameter domain. Calculations that overflow or produce nonpositive or nonfinite consumption raise `ValueError`.

## Limitations
A fixed horizon and certain returns do not represent longevity risk, unexpected inflation, sequence-of-returns risk, or extraordinary expenses. The model does not determine a safe withdrawal amount for real-world use. For a couple, joint survival and expenses following the death of one spouse are relevant limitations of the current simplification. Do not calibrate household-specific parameters without approval. Consult the original papers before attributing specific assumptions to their authors.
