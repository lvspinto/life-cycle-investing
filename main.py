"""Analytical retirement consumption with a fixed planning horizon."""

import math
from collections.abc import Sequence

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter


def _fit_interior_path_to_budget(
    opening_wealth: float,
    discounted_income: Sequence[float],
    discounted_growth: Sequence[float],
    remaining_years: int,
) -> tuple[int, float]:
    """Use the interior growth rule and return the length and initial consumption allowed by the tightest budget."""
    available = opening_wealth
    spending_factor = 0.0
    lowest_limit = math.inf
    segment_length = remaining_years
    for year in range(remaining_years):
        available += discounted_income[year]
        spending_factor += discounted_growth[year]
        limit = available / spending_factor
        if limit <= lowest_limit:
            lowest_limit = limit
            segment_length = year + 1

    # Recompute the selected budget with accurate sums to limit terminal roundoff.
    available = opening_wealth + math.fsum(discounted_income[:segment_length])
    spending_factor = math.fsum(discounted_growth[:segment_length])
    return segment_length, available / spending_factor


def optimal_consumption(
    initial_wealth: float,
    horizon: int,
    real_return: float,
    discount_factor: float,
    risk_aversion: float,
    *,
    annual_income: float = 0.0,
) -> list[float]:
    """Return optimal consumption with constant real income received before spending."""
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    values = (initial_wealth, real_return, discount_factor, risk_aversion, annual_income)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("model parameters must be finite")
    if initial_wealth < 0 or annual_income < 0 or (initial_wealth == 0 and annual_income == 0):
        raise ValueError("initial_wealth and annual_income must be nonnegative, with at least one positive")
    if real_return <= -1:
        raise ValueError("real_return must be greater than -1")
    if not 0 < discount_factor <= 1 or risk_aversion <= 0:
        raise ValueError("discount_factor must be in (0, 1] and risk_aversion positive")

    try:
        gross_return = 1 + real_return
        consumption_growth = (discount_factor * gross_return) ** (1 / risk_aversion)
        discounted_growth = [
            (consumption_growth / gross_return) ** year for year in range(horizon)
        ]
        discounted_income = [0.0] * horizon
        if annual_income > 0:
            discounted_income = [annual_income * (1 / gross_return) ** year for year in range(horizon)]
            if not all(math.isfinite(value) and value > 0 for value in discounted_income):
                raise ValueError("parameters exceed floating-point numerical limits")

        consumption_path = []
        opening_wealth = initial_wealth
        while len(consumption_path) < horizon:
            segment_length, initial_consumption = _fit_interior_path_to_budget(
                opening_wealth, discounted_income, discounted_growth, horizon - len(consumption_path)
            )
            consumption_path.extend(
                initial_consumption * consumption_growth**year for year in range(segment_length)
            )
            # The segment ends when the available resources have been spent.
            opening_wealth = 0.0
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("parameters exceed floating-point numerical limits") from error
    if not all(math.isfinite(value) and value > 0 for value in consumption_path):
        raise ValueError("parameters exceed floating-point numerical limits")
    return consumption_path


def _balance_from_discounted_cash_flows(
    initial_wealth: float,
    annual_income: float,
    consumption_so_far: Sequence[float],
    gross_return: float,
) -> float:
    """Sum cash flows at time zero, then express the balance in the last spending year."""
    discounted_flows = [initial_wealth]
    discount = 1.0
    for year, consumption in enumerate(consumption_so_far):
        discount = gross_return ** -year
        discounted_flows.append((annual_income - consumption) * discount)
    try:
        return math.fsum(discounted_flows) / discount
    except (OverflowError, ZeroDivisionError) as error:
        raise ValueError("wealth exceeds floating-point numerical limits") from error


def wealth_trajectory(
    initial_wealth: float,
    consumption_path: Sequence[float],
    real_return: float,
    *,
    annual_income: float = 0.0,
) -> list[float]:
    """Return wealth before each income payment, followed by terminal wealth.

    Roundoff residuals are retained so budget errors remain visible.
    """
    if not math.isfinite(initial_wealth) or initial_wealth < 0:
        raise ValueError("initial_wealth must be finite and nonnegative")
    if not math.isfinite(annual_income) or annual_income < 0:
        raise ValueError("annual_income must be finite and nonnegative")
    if initial_wealth == 0 and annual_income == 0:
        raise ValueError("initial_wealth or annual_income must be positive")
    if not math.isfinite(real_return) or real_return <= -1:
        raise ValueError("real_return must be finite and greater than -1")
    wealth = [initial_wealth]
    tolerance = 1e-10 * max(initial_wealth, annual_income)
    gross_return = 1 + real_return
    for year, consumption in enumerate(consumption_path):
        if not math.isfinite(consumption) or consumption <= 0:
            raise ValueError("consumption must be finite and positive")
        available = wealth[-1] + annual_income
        balance = available - consumption
        if consumption > available + tolerance:
            # A positive return can compound roundoff from earlier balances.
            if year == 0 or gross_return <= 1:
                raise ValueError("consumption exceeds available resources")
            balance = _balance_from_discounted_cash_flows(
                initial_wealth, annual_income, consumption_path[:year + 1], gross_return
            )
            if balance < -tolerance:
                raise ValueError("consumption exceeds available resources")
        next_wealth = balance * gross_return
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
        raise ValueError("provide T consumption observations and T+1 wealth observations for T >= 1")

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
        consumption_axis.set_title(f"{basis} consumption", loc="left")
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
    # First-year annual income in BRL, indexed to inflation thereafter.
    annual_income = 8_500.0 # teto INSS ~8500
    horizon = 30
    # Return options: keep either real_return or  both nominal_return and inflation
    # real_return = 0.08  # projection from november 2026 focus to year 2027
    nominal_return, inflation = 0.10, 0.04
    # Taxes are excluded throughout the model.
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
        initial_wealth, horizon, real_return, discount_factor, risk_aversion,
        annual_income=annual_income,
    )
    wealth = wealth_trajectory(initial_wealth, consumption_path, real_return, annual_income=annual_income)
    nominal_income = nominal_trajectory([annual_income] * horizon, inflation)
    nominal_consumption_path = nominal_trajectory(consumption_path, inflation)
    nominal_wealth = nominal_trajectory(wealth, inflation)
    print("Synthetic retirement example — real amounts in constant BRL; nominal amounts in current BRL")
    print("Income is received at the beginning of each year, before consumption.")
    print("Taxes are excluded from investment returns and household cash flows.")
    print(f"Real return: {real_return:.2%}; beta: {discount_factor:.6f}; gamma: {risk_aversion:g}")
    print(f"Inflation: {inflation:.2%}; annual real income: BRL {annual_income:,.2f}.")
    print("Real Wealth is measured before each income payment, in constant BRL.")
    print(f"{'Year':>4} {'Real Wealth':>18} {'Real Consumption':>18} "
          f"{'Nominal Consumption':>20} {'Nominal Income':>18}")
    for year, consumption in enumerate(consumption_path):
        print(f"{year:4d} {wealth[year]:18,.2f} {consumption:18,.2f} "
              f"{nominal_consumption_path[year]:20,.2f} {nominal_income[year]:18,.2f}")
    print(f"Terminal wealth (constant BRL): {wealth[-1]:.8f}")
    print("Fixed horizon and certain returns omit longevity and investment risks.")
    figure = plot_paths(consumption_path, wealth, nominal_consumption_path, nominal_wealth)
    figure.savefig("retirement_paths.png", dpi=150)
    print("Chart saved to retirement_paths.png")
    plt.show()
    plt.close(figure)


if __name__ == "__main__":
    main()
