"""Analytical benchmarks and economic invariants for the retirement model."""

import math
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import matplotlib.pyplot as plt

from main import main, optimal_consumption, plot_paths, wealth_trajectory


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

    def test_main_example_satisfies_budget_and_terminal_condition(self) -> None:
        with redirect_stdout(StringIO()), patch(
            "main.wealth_trajectory", wraps=wealth_trajectory
        ) as trajectory_calculator, patch("main.plot_paths") as plotter, patch(
            "main.plt.show"
        ), patch("main.plt.close"):
            main()

        trajectory_calculator.assert_called_once()
        initial_wealth, consumption_path, rate = trajectory_calculator.call_args.args
        self.assertEqual(initial_wealth, 1_000_000.0)
        self.assertEqual(len(consumption_path), 30)
        self.assertAlmostEqual(rate, 0.051, places=12)
        self.assertAlmostEqual(consumption_path[0], 61_389.41, delta=0.005)
        self.assertAlmostEqual(consumption_path[-1], 64_649.08, delta=0.005)
        self.assertTrue(all(value > 0 for value in consumption_path))
        growth = (0.96 * (1 + rate)) ** (1 / 5.0)
        for current, following in zip(consumption_path, consumption_path[1:]):
            self.assertAlmostEqual(following / current, growth, places=12)
        present_value = math.fsum(c / (1 + rate) ** t for t, c in enumerate(consumption_path))
        self.assertAlmostEqual(present_value, initial_wealth, delta=1e-8)
        wealth = wealth_trajectory(initial_wealth, consumption_path, rate)
        self.assertEqual(len(wealth), 31)
        self.assertTrue(all(value >= -1e-8 for value in wealth))
        self.assertAlmostEqual(wealth[-1], 0.0, delta=1e-8)
        plotter.assert_called_once_with(consumption_path, wealth)
        plotter.return_value.savefig.assert_called_once_with("retirement_paths.png", dpi=150)

    def test_plot_paths_aligns_withdrawals_and_terminal_wealth(self) -> None:
        for consumption, wealth in [([100.0], [100.0, 0.0]),
                                     ([40.0, 40.0, 40.0], [120.0, 80.0, 40.0, 0.0])]:
            with self.subTest(horizon=len(consumption)):
                figure = plot_paths(consumption, wealth)
                try:
                    consumption_axis, wealth_axis = figure.axes
                    consumption_line = consumption_axis.lines[0]
                    wealth_line = wealth_axis.lines[0]
                    self.assertEqual(list(consumption_line.get_xdata()), list(range(len(consumption))))
                    self.assertEqual(list(wealth_line.get_xdata()), list(range(len(wealth))))
                    self.assertEqual(list(consumption_line.get_ydata()), consumption)
                    self.assertEqual(list(wealth_line.get_ydata()), wealth)
                finally:
                    plt.close(figure)

    def test_plot_paths_rejects_inconsistent_horizons(self) -> None:
        for consumption, wealth in [([], [100.0]), ([100.0], [100.0]),
                                     ([100.0], [100.0, 0.0, 0.0])]:
            with self.subTest(consumption=consumption, wealth=wealth):
                with self.assertRaises(ValueError):
                    plot_paths(consumption, wealth)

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

        with self.assertRaisesRegex(ValueError, "withdrawal exceeds available wealth"):
            wealth_trajectory(1000.0, [withdrawal], 0.03)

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
