"""Fit relative cold-giant occurrence slopes from Fulton et al. (2021), Figs. 7–8.

python tools/fit_cold_occurrence.py

The inputs are approximate digitizations from https://doi.org/10.3847/1538-4365/abfcc1:
bin center, posterior mode (planets per 100 stars), roughly symmetric 68% error.
These are marginal fits, not a likelihood over the joint stellar sample. Fit in
linear rate space so the near-zero bins are not dropped or log-transformed.
"""

from collections.abc import Callable
from math import exp, log, sqrt

MASS = ((0.4, 5.7, 4), (0.6, 0.4, 2), (0.8, 6.1, 2),
        (1.0, 16, 3), (1.2, 18.7, 5), (1.4, 17, 11))
FEH = ((-0.425, 0.9, 2), (-0.275, 9.1, 4), (-0.125, 2.9, 2),
       (0.025, 7.5, 2), (0.175, 18.3, 4), (0.325, 25, 6))


def fit(bins: tuple[tuple[float, float, float], ...], transform: Callable[[float], float],
        grid: range) -> tuple[float, float, float]:
    points = tuple((transform(x), y, 1 / error**2) for x, y, error in bins)

    def loss(tick: int) -> tuple[float, float, float]:
        slope = tick / 1000
        values = tuple((exp(slope * x), y, w) for x, y, w in points)
        pivot = sum(z * y * w for z, y, w in values) / sum(z * z * w for z, _, w in values)
        return sum(w * (pivot * z - y)**2 for z, y, w in values), pivot, slope

    return min(map(loss, grid))


def _dex(x: float) -> float:
    return x * log(10)


if __name__ == "__main__":
    for label, bins, transform in (("Mass", MASS, log), ("[Fe/H]", FEH, _dex)):
        _, pivot, slope = fit(bins, transform, range(-5000, 6501))
        print(f"{label}: slope {slope:.2f}, fitted marginal pivot {pivot:.1f} per 100 hosts")
        print("  bin | measured ± approximate error | leave-one-out | flat leave-one-out")
        errors: list[tuple[float, float]] = []
        for i, (x, measured, error) in enumerate(bins):
            train = bins[:i] + bins[i + 1:]
            _, amplitude, tilt = fit(train, transform, range(-5000, 6501))
            predicted = amplitude * exp(tilt * transform(x))
            _, flat, _ = fit(train, transform, range(1))
            errors.append(((predicted - measured) / error, (flat - measured) / error))
            print(f"  {x:+.3f} | {measured:.1f} ± {error:.1f} | {predicted:.1f} | {flat:.1f}")
        print("  normalized leave-one-out RMS (fit, flat):",
              *(f"{sqrt(sum(e**2 for e in column) / len(errors)):.2f}" for column in zip(*errors)))
