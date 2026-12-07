"""Analytical benchmarks and economic invariants for the retirement model."""

import math
import unittest

import matplotlib.pyplot as plt

from main import nominal_trajectory, optimal_consumption, plot_paths, wealth_trajectory


class RetirementModelTests(unittest.TestCase):
    def test_single_withdrawal_consumes_initial_wealth(self) -> None:
        self.assertEqual(optimal_consumption(100.0, 1, 0.04, 0.95, 2.0), [100.0])

    def test_zero_return_and_no_discounting(self) -> None:
        consumption_path = optimal_consumption(120.0, 3, 0.0, 1.0, 2.0)
        self.assertEqual(consumption_path, [40.0, 40.0, 40.0])
        self.assertEqual(wealth_trajectory(120.0, consumption_path, 0.0), [120.0, 80.0, 40.0, 0.0])

    def test_constant_consumption_matches_annuity_due(self) -> None:
        rate = 0.03
        consumption_path = optimal_consumption(1000.0, 30, rate, 1 / (1 + rate), 2.0)
        expected = 1000 * rate / ((1 + rate) * (1 - (1 + rate) ** -30))
        for value in consumption_path:
            self.assertAlmostEqual(value, expected, places=10)

    def test_indexed_income_adds_to_constant_real_consumption(self) -> None:
        annual_income = 40.0
        rate = 0.03
        consumption = optimal_consumption(1000.0, 30, rate, 1 / (1 + rate), 2.0,
                                          annual_income=annual_income)
        annuity_due = 1000 * rate / ((1 + rate) * (1 - (1 + rate) ** -30))
        for amount in consumption:
            self.assertAlmostEqual(amount, annual_income + annuity_due, places=10)
        wealth = wealth_trajectory(1000.0, consumption, rate, annual_income=annual_income)
        self.assertAlmostEqual(wealth[-1], 0.0, delta=1e-8)

    def test_income_cannot_be_spent_before_it_is_received(self) -> None:
        consumption = optimal_consumption(10.0, 2, 0.0, 0.25, 1.0, annual_income=40.0)
        self.assertEqual(consumption, [50.0, 40.0])
        self.assertEqual(wealth_trajectory(10.0, consumption, 0.0, annual_income=40.0),
                         [10.0, 0.0, 0.0])
        with self.assertRaisesRegex(ValueError, "consumption exceeds available resources"):
            wealth_trajectory(10.0, [72.0, 18.0], 0.0, annual_income=40.0)

    def test_liquidity_constraint_can_bind_after_more_than_one_year(self) -> None:
        consumption = optimal_consumption(50.0, 4, 0.0, 0.5, 1.0, annual_income=40.0)
        for actual, expected in zip(consumption, [130 / 1.5, 130 / 3, 40.0, 40.0], strict=True):
            self.assertAlmostEqual(actual, expected)
        wealth = wealth_trajectory(50.0, consumption, 0.0, annual_income=40.0)
        for actual, expected in zip(wealth, [50.0, 10 / 3, 0.0, 0.0, 0.0], strict=True):
            self.assertAlmostEqual(actual, expected)

    def test_income_surplus_is_saved_when_consumption_grows(self) -> None:
        consumption = optimal_consumption(0.0, 2, 0.25, 1.0, 1.0, annual_income=45.0)
        self.assertEqual(consumption, [40.5, 50.625])
        self.assertEqual(wealth_trajectory(0.0, consumption, 0.25, annual_income=45.0),
                         [0.0, 5.625, 0.0])

    def test_invalid_annual_income(self) -> None:
        for invalid_income in [-1.0, math.nan, math.inf]:
            with self.subTest(annual_income=invalid_income):
                with self.assertRaises(ValueError):
                    optimal_consumption(100.0, 2, 0.0, 1.0, 2.0, annual_income=invalid_income)
                with self.assertRaises(ValueError):
                    wealth_trajectory(100.0, [100.0], 0.0, annual_income=invalid_income)

    def test_euler_budget_and_wealth_invariants(self) -> None:
        for rate, beta, gamma in [(0.04, 0.98, 2.0), (-0.02, 0.96, 1.0), (0.0, 0.9, 3.0)]:
            with self.subTest(rate=rate, beta=beta, gamma=gamma):
                consumption_path = optimal_consumption(1000.0, 20, rate, beta, gamma)
                consumption_growth = (beta * (1 + rate)) ** (1 / gamma)
                for current, following in zip(consumption_path, consumption_path[1:]):
                    self.assertAlmostEqual(following / current, consumption_growth, places=12)
                present_value = math.fsum(c / (1 + rate) ** t for t, c in enumerate(consumption_path))
                self.assertAlmostEqual(present_value, 1000.0, delta=1e-8)
                wealth = wealth_trajectory(1000.0, consumption_path, rate)
                self.assertEqual(len(wealth), 21)
                self.assertTrue(all(value >= -1e-8 for value in wealth))
                self.assertAlmostEqual(wealth[-1], 0.0, delta=1e-8)

    def test_fixed_reference_scenario_satisfies_budget_and_terminal_condition(self) -> None:
        initial_wealth = 1_000_000.0
        horizon = 30
        rate = 0.051
        discount_factor = 0.96
        risk_aversion = 5.0

        consumption_path = optimal_consumption(
            initial_wealth, horizon, rate, discount_factor, risk_aversion
        )

        self.assertEqual(len(consumption_path), horizon)
        self.assertAlmostEqual(consumption_path[0], 61_389.41, delta=0.005)
        self.assertAlmostEqual(consumption_path[-1], 64_649.08, delta=0.005)
        self.assertTrue(all(value > 0 for value in consumption_path))
        growth = (discount_factor * (1 + rate)) ** (1 / risk_aversion)
        for current, following in zip(consumption_path, consumption_path[1:]):
            self.assertAlmostEqual(following / current, growth, places=12)
        present_value = math.fsum(c / (1 + rate) ** t for t, c in enumerate(consumption_path))
        self.assertAlmostEqual(present_value, initial_wealth, delta=1e-8)
        wealth = wealth_trajectory(initial_wealth, consumption_path, rate)
        self.assertEqual(len(wealth), horizon + 1)
        self.assertTrue(all(value >= -1e-8 for value in wealth))
        self.assertAlmostEqual(wealth[-1], 0.0, delta=1e-8)

    def test_plot_paths_aligns_withdrawals_and_terminal_wealth(self) -> None:
        for consumption, wealth in [([100.0], [100.0, 0.0]),
                                     ([40.0, 40.0, 40.0], [120.0, 80.0, 40.0, 0.0])]:
            with self.subTest(horizon=len(consumption)):
                nominal_consumption = nominal_trajectory(consumption, 0.04)
                nominal_wealth = nominal_trajectory(wealth, 0.04)
                figure = plot_paths(consumption, wealth, nominal_consumption, nominal_wealth)
                try:
                    self.assertEqual(len(figure.axes), 4)
                    for axis, expected in zip(
                        figure.axes, [consumption, nominal_consumption, wealth, nominal_wealth]
                    ):
                        self.assertEqual(list(axis.lines[0].get_xdata()), list(range(len(expected))))
                        self.assertEqual(list(axis.lines[0].get_ydata()), expected)
                    self.assertIn("Real consumption", figure.axes[0].get_title(loc="left"))
                    self.assertIn("Nominal consumption", figure.axes[1].get_title(loc="left"))
                    self.assertIn("constant BRL", figure.axes[0].get_ylabel())
                    self.assertIn("current BRL", figure.axes[1].get_ylabel())
                finally:
                    plt.close(figure)

    def test_plot_paths_rejects_inconsistent_horizons(self) -> None:
        for consumption, wealth in [([], [100.0]), ([100.0], [100.0]),
                                     ([100.0], [100.0, 0.0, 0.0])]:
            with self.subTest(consumption=consumption, wealth=wealth):
                with self.assertRaises(ValueError):
                    plot_paths(consumption, wealth, consumption, wealth)

        for nominal_consumption, nominal_wealth in [([], [100.0, 0.0]), ([100.0], [100.0])]:
            with self.subTest(nominal_consumption=nominal_consumption, nominal_wealth=nominal_wealth):
                with self.assertRaises(ValueError):
                    plot_paths([100.0], [100.0, 0.0], nominal_consumption, nominal_wealth)

    def test_nominal_conversion_matches_compound_inflation(self) -> None:
        real_path = [100.0, 100.0, 100.0]
        for inflation, expected in [(0.0, [100.0, 100.0, 100.0]),
                                    (0.1, [100.0, 110.0, 121.0]),
                                    (-0.1, [100.0, 90.0, 81.0])]:
            with self.subTest(inflation=inflation):
                nominal = nominal_trajectory(real_path, inflation)
                for actual, target in zip(nominal, expected):
                    self.assertAlmostEqual(actual, target, places=10)
                self.assertEqual(len(nominal), len(real_path))
        self.assertEqual(real_path, [100.0, 100.0, 100.0])
        self.assertEqual(nominal_trajectory([100.0], 0.1), [100.0])

    def test_nominal_paths_satisfy_equivalent_budget_recurrence(self) -> None:
        real_return = 0.03
        inflation = 0.04
        annual_income = 40.0
        consumption = optimal_consumption(1000.0, 20, real_return, 0.96, 5.0,
                                          annual_income=annual_income)
        wealth = wealth_trajectory(1000.0, consumption, real_return, annual_income=annual_income)
        nominal_consumption = nominal_trajectory(consumption, inflation)
        nominal_wealth = nominal_trajectory(wealth, inflation)
        nominal_gross_return = (1 + real_return) * (1 + inflation)
        for year, withdrawal in enumerate(nominal_consumption):
            self.assertAlmostEqual(
                nominal_wealth[year + 1],
                (nominal_wealth[year] + annual_income * (1 + inflation) ** year - withdrawal)
                * nominal_gross_return,
                delta=1e-8,
            )
        self.assertAlmostEqual(nominal_wealth[-1], 0.0, delta=1e-8)
        residual = nominal_trajectory([100.0, -1e-8], inflation)
        self.assertAlmostEqual(residual[-1], -1.04e-8, delta=1e-20)

    def test_nominal_conversion_rejects_invalid_inputs(self) -> None:
        for inflation in [-1.0, -1.1, math.nan, math.inf]:
            with self.subTest(inflation=inflation), self.assertRaises(ValueError):
                nominal_trajectory([100.0], inflation)
        for value in [math.nan, math.inf]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                nominal_trajectory([value], 0.04)

    def test_nominal_conversion_rejects_numerical_overflow(self) -> None:
        for path, inflation in [([1.0, 1e308], 1.0), ([1.0] * 1100, 1.0)]:
            with self.subTest(inflation=inflation, horizon=len(path)), self.assertRaises(ValueError):
                nominal_trajectory(path, inflation)

    def test_nominal_conversion_rejects_underflow_and_preserves_zero(self) -> None:
        smallest_positive = math.nextafter(0.0, 1.0)
        for path in ([1e-300] * 200, [1.0, smallest_positive],
                     [1.0, -smallest_positive], [1.0] * 1100):
            with self.subTest(horizon=len(path)), self.assertRaisesRegex(
                ValueError, "nominal amounts exceed floating-point numerical limits"
            ):
                nominal_trajectory(path, -0.5)
        self.assertEqual(nominal_trajectory([1.0, 0.0], -0.5), [1.0, 0.0])
        self.assertEqual(
            nominal_trajectory([1.0, 2 * smallest_positive], -0.5),
            [1.0, smallest_positive],
        )

    def test_withdrawal_at_roundoff_limit_retains_residual(self) -> None:
        initial_wealth = 1000.0
        withdrawal = initial_wealth + 1e-7
        rate = 0.03

        wealth = wealth_trajectory(initial_wealth, [withdrawal], rate)

        self.assertEqual(len(wealth), 2)
        self.assertEqual(wealth[0], initial_wealth)
        self.assertLess(wealth[-1], 0.0)
        self.assertAlmostEqual(wealth[-1], -1.03e-7, delta=1e-12)

    def test_withdrawal_above_roundoff_limit_is_rejected(self) -> None:
        limit = 1000.0 + 1e-7
        withdrawal = math.nextafter(limit, math.inf)

        with self.assertRaisesRegex(ValueError, "consumption exceeds available resources"):
            wealth_trajectory(1000.0, [withdrawal], 0.03)

    def test_long_horizon_rechecks_apparent_shortfall_in_present_value(self) -> None:
        initial_wealth = 1_000_000.0
        annual_income = 24_000.0
        horizon = 80
        rate = 0.20
        consumption = optimal_consumption(
            initial_wealth, horizon, rate, 1 / (1 + rate), 5.0, annual_income=annual_income
        )

        wealth = wealth_trajectory(initial_wealth, consumption, rate, annual_income=annual_income)

        self.assertEqual(len(wealth), horizon + 1)
        self.assertAlmostEqual(wealth[-1], 0.0, delta=0.00012)

        consumption[-1] += 0.01
        with self.assertRaisesRegex(ValueError, "consumption exceeds available resources"):
            wealth_trajectory(initial_wealth, consumption, rate, annual_income=annual_income)

    def test_invalid_model_parameters(self) -> None:
        valid = [1000.0, 30, 0.03, 0.97, 2.0]
        for index, invalid in [(0, 0.0), (0, math.inf), (1, 0), (1, 2.5), (1, True),
                               (2, -1.0), (2, math.nan), (3, 0.0), (3, 1.1), (4, 0.0)]:
            parameters = valid.copy()
            parameters[index] = invalid
            with self.subTest(index=index, invalid=invalid), self.assertRaises(ValueError):
                optimal_consumption(*parameters)

    def test_numerically_unrepresentable_solution(self) -> None:
        with self.assertRaises(ValueError):
            optimal_consumption(1000.0, 1000, -0.99, 1.0, 100.0)

    def test_invalid_wealth_inputs(self) -> None:
        for wealth, withdrawals, rate in [(0.0, [1.0], 0.0), (100.0, [101.0], 0.0),
                                          (100.0, [math.nan], 0.0), (100.0, [0.0], 0.0),
                                          (100.0, [1.0], -1.0)]:
            with self.subTest(wealth=wealth, withdrawals=withdrawals, rate=rate):
                with self.assertRaises(ValueError):
                    wealth_trajectory(wealth, withdrawals, rate)


if __name__ == "__main__":
    unittest.main()
