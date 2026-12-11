"""Contracts for the volatile history, the energy balance and the radiation tables."""

import math

from galactic import energy_balance as eb
from galactic import radiation, volatiles
from galactic.bombardment import Impact
from galactic.procgen import SeededRandom
from galactic.volatiles import Reservoirs

EARTH = volatiles.Planet(volatiles.M_EARTH, 6371.0, 5514.0, 5772.0, 1.0, 1.0, 0.0167, 23.44, False, 4.57e9, 0.71)
SPECIES = ("CO2", "N2", "O2", "H2O")


def earth_ledger() -> dict[str, Reservoirs]:
    m = volatiles.M_EARTH
    return {"CO2": Reservoirs(interior=volatiles.EARTH_MANTLE_CO2 * m, crust=volatiles.EARTH_SURFACE_CO2 * m),
            "N2": Reservoirs(interior=volatiles.EARTH_MANTLE_N2 * m, atmosphere=volatiles.EARTH_SURFACE_N2 * m),
            "O2": Reservoirs(), "H2O": Reservoirs(surface=volatiles.EARTH_OCEAN_KG)}


def giant_impact(time_myr: float, momentum_ratio: float) -> Impact:
    """A giant impact with v·m/(v_esc·M) = momentum_ratio, arriving at 1.5 v_esc."""
    speed = 1.5 * EARTH.escape_m_s
    mass = momentum_ratio * EARTH.escape_m_s * EARTH.mass_kg / speed
    return Impact(time_myr, mass, 0.0, "native", "R", 0.5 * mass * speed**2 / EARTH.mass_kg)


def pressures(record) -> dict[str, float]:
    return volatiles.partial_pressures_bar({s: record.species(s) for s in SPECIES}, EARTH)


def test_present_earth_reproduces_its_calibration():
    """Cloud cover and longwave cloud forcing were fitted to 288 K and Bond albedo 0.306."""
    column = radiation.column(5772.0, n2_bar=0.99, co2_bar=2.8e-4)
    balance = eb.solve(column, flux_w_m2=1361.0, star_temperature_k=5772.0, ground=eb.Ground(0.71),
                       geometry_=eb.geometry(locked=False, axial_tilt_deg=23.44),
                       diffusion=eb.diffusion_w_m2_k(locked=False, pressure_bar=1.0,
                                                     partial_bar={"N2": 0.78, "O2": 0.21, "CO2": 2.8e-4}),
                       start_k=288.0)
    assert abs(balance.mean_k - 288.0) < 1.0
    assert abs(balance.planetary_albedo - 0.306) < 0.005
    assert balance.temperatures_k[0] > balance.temperatures_k[-1] + 30  # equator warmer than pole


def test_a_snowball_stays_frozen_where_a_thawed_planet_stays_thawed():
    """Same air, same sunlight: the state depends on where the climate starts (ice-albedo hysteresis)."""
    column = radiation.column(5772.0, n2_bar=1.0, co2_bar=2.8e-4)
    kwargs = dict(flux_w_m2=1361.0, star_temperature_k=5772.0, ground=eb.Ground(0.71),
                  geometry_=eb.geometry(locked=False, axial_tilt_deg=23.44), diffusion=0.58)
    warm = eb.solve(column, start_k=290.0, **kwargs)
    cold = eb.solve(column, start_k=230.0, **kwargs)
    assert warm.mean_k > 280 and cold.mean_k < 250


def test_adding_fit_reproduces_dark_surfaces_from_brighter_nodes():
    """The Sun table starts at surface albedo 0.2; oceans are darker. Check the extrapolation on the
    3000 K table, which has the dark nodes, by fitting only its 0.2–0.45 nodes."""
    column = radiation.column(3000.0, n2_bar=1.0, co2_bar=4e-4)
    piece = column.thermal
    for k in (7, 12):
        for zenith in (0.0, 58.6677):
            values, _ = piece._curve(k, zenith)
            axis = piece.surfalb
            fit = radiation._adding_fit(axis[3], axis[4], axis[5], values[3], values[4], values[5])
            r, t, offset = fit
            for i in (0, 1, 2):
                assert abs(offset + t * axis[i] / (1 - r * axis[i]) - values[i]) < 1e-3


def test_compositions_outside_the_tables_say_so():
    assert radiation.column(5772.0, n2_bar=1.0, co2_bar=0.01).basis == "hextor-sun"
    assert radiation.column(5772.0, n2_bar=3.0, co2_bar=0.01).basis == "hextor-sun-clamped"
    assert radiation.column(3000.0, n2_bar=0.5, co2_bar=2.0).basis == "hextor-3000k-clamped"
    assert radiation.column(5772.0, n2_bar=0.003, co2_bar=0.003) is None  # Mars-thin: grey model
    assert radiation.column(5772.0, n2_bar=3.0, co2_bar=90.0) is None  # Venus-thick: grey model


def test_earth_history_ends_temperate_with_earth_like_co2():
    """Earth's own outgassing and weathering, run from a faint young Sun, end near present Earth."""
    record, balance = volatiles.evolve(SeededRandom(1, "test"), EARTH, retains_atmosphere=True,
                                       ledger=earth_ledger())
    co2 = pressures(record)["CO2"]
    assert 280 < balance.mean_k < 296
    assert 1e-4 < co2 < 1e-3
    assert volatiles.liquid_fraction(balance, EARTH, {s: record.species(s) for s in SPECIES}) > 0.3
    assert any(e.kind == "limit_cycle" for e in record.events)  # the faint young Sun's snowball episodes


def test_every_kilogram_is_accounted_for():
    impacts = (giant_impact(300.0, 0.3), Impact(1000.0, 1e17, 50.0, "reservoir", "O", 0.5 * 1e17 * 2e4**2 / EARTH.mass_kg))
    start = earth_ledger()
    record, _ = volatiles.evolve(SeededRandom(2, "test"), EARTH, retains_atmosphere=True, ledger=dict(start),
                                 giant_impacts=impacts[:1], impacts=impacts[1:])
    for species in SPECIES:
        before = start[species].bound
        after = record.species(species)
        assert math.isclose(after.bound + after.space, before + after.delivered, rel_tol=1e-9), species


def test_the_same_impact_late_leaves_less_air_than_early():
    """An early loss has billions of years of outgassing to make up; a late one does not."""
    def nitrogen(time_myr: float) -> float:
        record, _ = volatiles.evolve(SeededRandom(3, "test"), EARTH, retains_atmosphere=True, ledger=earth_ledger(),
                                     giant_impacts=(giant_impact(time_myr, 0.55),))
        assert any(e.kind == "giant_impact" for e in record.events)
        return pressures(record)["N2"]

    assert nitrogen(4400.0) < 0.97 * nitrogen(50.0)


def test_a_dry_planet_keeps_its_carbon_in_the_air():
    """No water, no weathering: Venus's outgassed CO2 stays up, and its oceans are gone to the runaway."""
    venus = volatiles.Planet(4.867e24, 6051.8, 5243.0, 5772.0, 1.0, 0.723, 0.0068, 177.4, False, 4.57e9, 0.5)
    record, balance = volatiles.evolve(SeededRandom(4, "test"), venus, retains_atmosphere=True)
    assert record.h2o.surface == 0 and any(e.kind == "runaway" for e in record.events)
    assert record.co2.atmosphere > 10 * record.co2.crust
    assert balance.mean_k > 600


def test_an_escaping_planet_keeps_no_air():
    record, _ = volatiles.evolve(SeededRandom(5, "test"), EARTH, retains_atmosphere=False, ledger=earth_ledger())
    assert sum(pressures(record).values()) == 0
    assert record.n2.space > 0
