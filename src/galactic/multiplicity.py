"""Deterministic stellar families for procedural galaxy records."""

from __future__ import annotations

import math
from dataclasses import replace

from .model import Star
from .orbits import AU_KM
from .procgen import SeededRandom
from .stars import main_sequence_star
from .stellar import M_SUN, Pair, PairOrbit, StellarEnvironment


def _order(rng: SeededRandom, primary: Star) -> int:
    mass = primary.mass_kg / M_SUN
    if primary.spectral_class == "M" and mass > 0.08:
        # Winters et al. 2019: 26.8% multiple, 32.4 companions per 100 primaries.
        # Represent excess companions with triples in this mass range.
        draw = rng.uniform(0, 1)
        return 1 if draw < 0.732 else 2 if draw < 0.944 else 3
    if 0.7 <= mass <= 1.3 and primary.spectral_class in "FGK":
        # Raghavan et al. 2010: the observed solar-type order distribution.
        draw = rng.uniform(0, 1)
        return 1 if draw < 0.56 else 2 if draw < 0.89 else 3 if draw < 0.97 else 4
    return 1


def component_count(seed: int, code: str, primary: Star) -> int:
    """Count components without assembling their orbits or planetary systems."""
    return _order(SeededRandom(seed, f"{code}/stars"), primary)


def draw_environment(seed: int, code: str, primary: Star) -> StellarEnvironment:
    rng = SeededRandom(seed, f"{code}/stars")
    count = _order(rng, primary)
    if count == 1:
        return StellarEnvironment.single(primary)

    mass_solar = primary.mass_kg / M_SUN
    # A bounded mass-ratio prior; rank the companions before assigning component identifiers.
    masses = sorted((mass_solar * rng.uniform(max(0.1, 0.08 / mass_solar), 1)
                     for _ in range(count - 1)), reverse=True)
    root: Star | Pair = replace(primary, name=f"{primary.name} A")
    previous_apocentre = 0.0
    for index, mass in enumerate(masses):
        component = chr(ord("B") + index)
        companion = replace(main_sequence_star(f"{primary.name} {component}", mass), component=component)
        total_mass = root.mass_kg / M_SUN + mass
        if index == 0:
            # Raghavan's solar-type period distribution; log-separation approximation for M dwarfs.
            axis = (10 ** rng.gauss(1, 0.9) if primary.spectral_class == "M" else
                    (total_mass * (10 ** rng.gauss(5.03, 2.28) / 365.25) ** 2) ** (1 / 3))
            axis = min(axis, 3000 / 25 ** (count - 2))
            clearance = 1.2 * (primary.radius_km + companion.radius_km) / AU_KM
        else:
            # Keep each outer pericentre at least five inner apocentres out.
            axis = previous_apocentre * 10 ** rng.uniform(0.7, 1.1)
            clearance = 5 * previous_apocentre
        circular = math.sqrt(axis**3 / total_mass) * 365.25 < 12
        eccentricity = 0.0 if circular else rng.uniform(0, 0.65)
        axis = max(axis, clearance / (1 - eccentricity))
        root = Pair(root, companion, PairOrbit(axis, eccentricity, abs(rng.gauss(0, 5)), rng.uniform(0, 360)))
        previous_apocentre = axis * (1 + eccentricity)
    return StellarEnvironment(root)
