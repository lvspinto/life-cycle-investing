"""Analytical retirement consumption with a fixed planning horizon."""

import math
from collections.abc import Sequence

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter


def optimal_consumption(
    initial_wealth: float,
    horizon: int,
    real_return: float,
    discount_factor: float,
    risk_aversion: float,
) -> list[float]:
    """Return optimal beginning-of-year withdrawals in constant purchasing power."""
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    values = (initial_wealth, real_return, discount_factor, risk_aversion)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("model parameters must be finite")
    if initial_wealth <= 0 or real_return <= -1:
        raise ValueError("initial_wealth must be positive and real_return greater than -1")
    if not 0 < discount_factor <= 1 or risk_aversion <= 0:
        raise ValueError("discount_factor must be in (0, 1] and risk_aversion positive")

    try:
        gross_return = 1 + real_return
        consumption_growth = (discount_factor * gross_return) ** (1 / risk_aversion)
        present_value_factor = math.fsum(
            (consumption_growth / gross_return) ** year for year in range(horizon)
        )
        initial_consumption = initial_wealth / present_value_factor
        consumption_path = [initial_consumption * consumption_growth**year for year in range(horizon)]
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("parameters exceed floating-point numerical limits") from error
    if not all(math.isfinite(value) and value > 0 for value in consumption_path):
        raise ValueError("parameters exceed floating-point numerical limits")
    return consumption_path


def wealth_trajectory(
    initial_wealth: float, consumption_path: Sequence[float], real_return: float
) -> list[float]:
    """Return wealth before each withdrawal, followed by terminal wealth.

    Roundoff residuals are retained so budget errors remain visible.
    """
    if not math.isfinite(initial_wealth) or initial_wealth <= 0:
        raise ValueError("initial_wealth must be finite and positive")
    if not math.isfinite(real_return) or real_return <= -1:
        raise ValueError("real_return must be finite and greater than -1")
    wealth = [initial_wealth]
    tolerance = 1e-10 * initial_wealth
    for withdrawal in consumption_path:
        if not math.isfinite(withdrawal) or withdrawal <= 0:
            raise ValueError("withdrawals must be finite and positive")
        if withdrawal > wealth[-1] + tolerance:
            raise ValueError("withdrawal exceeds available wealth")
        next_wealth = (wealth[-1] - withdrawal) * (1 + real_return)
        if not math.isfinite(next_wealth):
            raise ValueError("wealth exceeds floating-point numerical limits")
        wealth.append(next_wealth)
    return wealth


def nominal_trajectory(real_path: Sequence[float], inflation: float) -> list[float]:
    """Convert time-zero purchasing power to current BRL at each yearly index."""
    if not math.isfinite(inflation) or inflation <= -1:
        raise ValueError("inflation must be finite and greater than -1")
    if not all(math.isfinite(value) for value in real_path):
        raise ValueError("real amounts must be finite")
    nominal_path = []
    try:
        for year, value in enumerate(real_path):
            price_level = (1 + inflation) ** year
            nominal_value = value * price_level
            if (
                price_level <= 0
                or not math.isfinite(nominal_value)
                or (value != 0 and nominal_value == 0)
            ):
                raise ValueError("nominal amounts exceed floating-point numerical limits")
            nominal_path.append(nominal_value)
    except OverflowError as error:
        raise ValueError("nominal amounts exceed floating-point numerical limits") from error
    return nominal_path


def plot_paths(
    consumption_path: Sequence[float],
    wealth: Sequence[float],
    nominal_consumption_path: Sequence[float],
    nominal_wealth: Sequence[float],
) -> Figure:
    """Plot real and nominal paths in columns, with consumption above wealth."""
    if (
        len(consumption_path) == 0
        or len(wealth) != len(consumption_path) + 1
        or len(nominal_consumption_path) != len(consumption_path)
        or len(nominal_wealth) != len(wealth)
    ):
        raise ValueError("provide T withdrawals and T+1 wealth observations for T >= 1")

    figure, axes = plt.subplots(
        2, 2, sharex=True, figsize=(14, 8), layout="constrained"
    )
    figure.suptitle("Retirement consumption and wealth", fontsize=16)
    for column, (consumption, balances, basis, units) in enumerate([
        (consumption_path, wealth, "Real", "constant BRL"),
        (nominal_consumption_path, nominal_wealth, "Nominal", "current BRL"),
    ]):
        consumption_axis, wealth_axis = axes[:, column]
        consumption_axis.plot(
            range(len(consumption)), consumption,
            color="tab:blue", marker="o", markersize=3, linewidth=2,
        )
        consumption_axis.set_title(f"{basis} consumption — beginning-of-year withdrawals", loc="left")
        consumption_axis.set_ylabel(f"Annual consumption ({units})")
        wealth_axis.plot(
            range(len(balances)), balances,
            color="teal", marker="o", markersize=3, linewidth=2,
        )
        wealth_axis.set_title(f"{basis} opening wealth and terminal balance", loc="left")
        wealth_axis.set_ylabel(f"Wealth ({units})")
        wealth_axis.set_xlabel("Year since retirement (t)")
    for axis in axes.flat:
        axis.set_xlim(0, len(consumption_path))
        axis.xaxis.set_major_locator(MaxNLocator(integer=True))
        axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        axis.grid(alpha=0.25)
        axis.spines[["top", "right"]].set_visible(False)

    return figure


def main() -> None:
    """Display a synthetic example; these parameters are not a calibration."""
    initial_wealth = 1_000_000.0
    horizon = 30
    # Return options: keep exactly one assignment active.
    # real_return = 0.08  # projection from november 2026 focus to year 2027
    # Exact inflation adjustment; taxes are excluded throughout the model.
    nominal_return = 0.10
    inflation = 0.04
    real_return = (1 + nominal_return) / (1 + inflation) - 1

    # Discount factor options: keep exactly one assignment active.
    # Constant-consumption benchmark: beta * (1 + real_return) = 1.
    discount_factor = 1 / (1 + real_return)
    # Annual factor in Bagliano, Fugazza, and Nicodano (2020), Table 1; see README.
    # discount_factor = 0.96

    # Sensitivity value used in CGM, whose benchmark uses gamma = 10.
    # Here gamma controls intertemporal substitution; there is no investment risk.
    risk_aversion = 5.0
    
    consumption_path = optimal_consumption(
        initial_wealth, horizon, real_return, discount_factor, risk_aversion
    )
    wealth = wealth_trajectory(initial_wealth, consumption_path, real_return)
    nominal_consumption_path = nominal_trajectory(consumption_path, inflation)
    nominal_wealth = nominal_trajectory(wealth, inflation)
    print("Synthetic retirement example — real amounts in constant BRL; nominal amounts in current BRL")
    print("Withdrawals occur at the beginning of each year.")
    print("Taxes are excluded from investment returns and withdrawals.")
    print(f"Real return: {real_return:.2%}; beta: {discount_factor:.6f}; gamma: {risk_aversion:g}")
    print(f"Inflation: {inflation:.2%}; Real Wealth is measured before each withdrawal, in constant BRL.")
    print(f"{'Year':>4} {'Real Wealth':>18} {'Real Consumption':>18} {'Nominal Consumption':>20}")
    for year, withdrawal in enumerate(consumption_path):
        print(f"{year:4d} {wealth[year]:18,.2f} {withdrawal:18,.2f} {nominal_consumption_path[year]:20,.2f}")
    print(f"Terminal wealth (constant BRL): {wealth[-1]:.8f}")
    print("Fixed horizon and certain returns omit longevity and investment risks.")
    figure = plot_paths(consumption_path, wealth, nominal_consumption_path, nominal_wealth)
    figure.savefig("retirement_paths.png", dpi=150)
    print("Chart saved to retirement_paths.png")
    plt.show()
    plt.close(figure)


if __name__ == "__main__":
    main()
