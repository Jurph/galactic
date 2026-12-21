"""Contracts for the volatile history, the energy balance and the radiation tables."""

import math
from dataclasses import replace

import pytest

from galactic import energy_balance as eb
from galactic import radiation, stellar_history, volatiles
from galactic.surface import cover_materials
from galactic.bombardment import Impact
from galactic.procgen import SeededRandom
from galactic.volatiles import Reservoirs

EARTH = volatiles.Planet(volatiles.M_EARTH, 6371.0, 5514.0, 5772.0, 1.0, 1.0, 0.0167, 23.44, False, 4.57e9, 0.71, 1.0,
                         volatiles.EARTH_COMPOSITION)
VENUS = volatiles.Planet(4.867e24, 6051.8, 5243.0, 5772.0, 1.0, 0.723, 0.0068, 177.4, False, 4.57e9, 0.5, 1.0,
                         replace(volatiles.EARTH_COMPOSITION, water_coverage=0.5))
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


EARTH_LAND = tuple(cover_materials(volatiles.EARTH_COMPOSITION, oxidizing=True, cold=False, molten=False,
                                   tidal_heating_io=0.0, liquid_water_gyr=volatiles.EARTH_LIQUID_WATER_GYR,
                                   exposed_core=False).items())


def pressures(record) -> dict[str, float]:
    return volatiles.partial_pressures_bar({s: record.species(s) for s in SPECIES}, EARTH)


def test_present_earth_reproduces_its_calibration():
    """Cloud cover and longwave cloud forcing were fitted to 288 K and Bond albedo 0.306, with Earth's land
    built by the same rules as any planet's (its composition and 4.4 Gyr of liquid water)."""
    column = radiation.column(5772.0, n2_bar=0.99, o2_bar=0.0, co2_bar=2.8e-4, gravity_m_s2=9.81)
    balance = eb.solve(column, flux_w_m2=1361.0, star_temperature_k=5772.0, ground=eb.Ground(0.71, land=EARTH_LAND),
                       geometry_=eb.geometry(locked=False, axial_tilt_deg=23.44),
                       diffusion=eb.diffusion_w_m2_k(locked=False, pressure_bar=1.0,
                                                     partial_bar={"N2": 0.78, "O2": 0.21, "CO2": 2.8e-4}),
                       start_k=288.0)
    assert abs(balance.mean_k - 288.0) < 1.0
    assert abs(balance.planetary_albedo - 0.306) < 0.005
    assert balance.temperatures_k[0] > balance.temperatures_k[-1] + 30  # equator warmer than pole


def test_a_snowball_stays_frozen_where_a_thawed_planet_stays_thawed():
    """Same air, same sunlight: the state depends on where the climate starts (ice-albedo hysteresis)."""
    column = radiation.column(5772.0, n2_bar=1.0, o2_bar=0.0, co2_bar=2.8e-4, gravity_m_s2=9.81)
    kwargs = dict(flux_w_m2=1361.0, star_temperature_k=5772.0, ground=eb.Ground(0.71, land=EARTH_LAND),
                  geometry_=eb.geometry(locked=False, axial_tilt_deg=23.44), diffusion=0.58)
    warm = eb.solve(column, start_k=290.0, **kwargs)
    cold = eb.solve(column, start_k=230.0, **kwargs)
    assert warm.mean_k > 280 and cold.mean_k < 250


def test_adding_fit_reproduces_dark_surfaces_from_brighter_nodes():
    """The Sun table starts at surface albedo 0.2; oceans are darker. Check the extrapolation on the
    3000 K table, which has the dark nodes, by fitting only its 0.2–0.45 nodes."""
    column = radiation.column(3000.0, n2_bar=1.0, o2_bar=0.0, co2_bar=4e-4, gravity_m_s2=9.81)
    piece = column.thermal
    for k in (7, 12):
        for zenith in (0.0, 58.6677):
            values, _ = piece._curve(k, zenith)
            axis = piece.surfalb
            fit = radiation._adding_fit(axis[3], axis[4], axis[5], values[3], values[4], values[5])
            r, t, offset = fit
            for i in (0, 1, 2):
                assert abs(offset + t * axis[i] / (1 - r * axis[i]) - values[i]) < 2e-3  # uint16 albedos: 1/4000 steps


def test_compositions_outside_the_tables_say_so():
    def basis(star_k: float, n2: float, co2: float, o2: float = 0.0) -> str | None:
        column = radiation.column(star_k, n2_bar=n2, o2_bar=o2, co2_bar=co2, gravity_m_s2=9.81)
        return None if column is None else column.basis

    assert basis(5772.0, 1.0, 0.01) == "hextor-sun"
    assert basis(5772.0, 0.5, 0.01) == "hextor-sun-clamped"  # less N2 than the Sun table holds
    assert basis(5772.0, 3.0, 0.01) == "hextor-sun+rayleigh"  # more is added as a scattering layer
    assert basis(3000.0, 0.5, 2.0) == "hextor-3000k-clamped"
    assert basis(3000.0, 1.0, 0.01, o2=150.0) == "hextor-3000k+rc+rayleigh"
    assert basis(5772.0, 0.003, 0.003) is None  # Mars-thin: grey model
    assert basis(5772.0, 3.0, 90.0) == "hextor-sun-clamped+rc+rayleigh"  # dry Venus-like air: climate_now's grey


def test_air_below_the_tables_radiates_from_its_adiabat_and_scatters_more():
    """Past 20 bar the table's column sits on an adiabat (Robinson & Catling 2012): the OLR joins the table
    at its top, falls as the surface sinks deeper at the same temperature, and the albedo climbs."""
    def thick(n2: float):
        return radiation.column(3000.0, n2_bar=n2, o2_bar=0.0, co2_bar=0.01, gravity_m_s2=9.81)

    at_top, just_below = thick(19.99), thick(20.01)
    assert abs(just_below.olr_w_m2(300.0) / at_top.olr_w_m2(300.0) - 1) < 0.01
    assert abs(just_below.albedo(300.0, 60.0, 0.1) - at_top.albedo(300.0, 60.0, 0.1)) < 0.01
    deep, deeper = thick(50.0), thick(200.0)
    assert deeper.olr_w_m2(400.0) < deep.olr_w_m2(400.0) < at_top.olr_w_m2(400.0)
    assert deeper.albedo(400.0, 60.0, 0.1) > deep.albedo(400.0, 60.0, 0.1) > at_top.albedo(300.0, 60.0, 0.1)


def test_earth_history_ends_temperate_with_earth_like_co2():
    """Earth's own outgassing and weathering, run from a faint young Sun, end near present Earth."""
    snapshot = volatiles.evolve(SeededRandom(1, "test"), EARTH, retains_atmosphere=True, ledger=earth_ledger())
    assert 280 < snapshot.climate.surface_temperature_k < 296
    assert 1e-4 < dict(snapshot.atmosphere.gases)["CO2"] < 1e-3
    assert snapshot.climate.ocean_fraction > 0.3
    assert snapshot.volatiles.liquid_since_myr is not None
    assert snapshot.climate.solver_converged is True
    assert any(e.kind == "limit_cycle" for e in snapshot.volatiles.events)  # faint young Sun snowballs


def test_every_kilogram_is_accounted_for():
    """Bound + lost to space + consumed (water split by photolysis, O2 into rock) balances what the planet
    started with, was delivered and made (photolytic O2), on a planet that keeps its oceans and on one
    that steams them away."""
    impacts = (giant_impact(300.0, 0.3), Impact(1000.0, 1e17, 50.0, "reservoir", "O", 0.5 * 1e17 * 2e4**2 / EARTH.mass_kg))
    for planet in (EARTH, VENUS):
        start = earth_ledger()
        record = volatiles.evolve(SeededRandom(2, "test"), planet, retains_atmosphere=True, ledger=start,
                                  giant_impacts=impacts[:1], impacts=impacts[1:]).volatiles
        for species in SPECIES:
            before = start[species].bound
            after = record.species(species)
            assert math.isclose(after.bound + after.space + after.consumed,
                                before + after.delivered + after.produced, rel_tol=1e-9), species
    assert record.h2o.consumed > 0 and record.o2.produced > 0  # Venus split its water


def test_dated_impact_adds_its_water_once_and_publishes_a_frozen_world():
    arrival_myr = 1000.0
    dry = replace(volatiles.EARTH_COMPOSITION, water_coverage=0.0)
    planet = replace(EARTH, distance_au=8.0, eccentricity=0.0, axial_tilt_deg=0.0,
                     age_years=arrival_myr * 1e6, water_cover=0.0, composition=dry)
    initial = {**dict.fromkeys(SPECIES, Reservoirs()), "N2": Reservoirs(atmosphere=5e18)}
    # At escape speed the impact model retains the whole volatile payload. The O impactor's
    # 2.102% hydrogen by mass is about 18.78% water: 1.878e20 kg for a 1e21 kg body.
    mass = 1e21
    impact = Impact(arrival_myr, mass, 0.0, "reservoir", "O",
                    0.5 * mass * planet.escape_m_s**2 / planet.mass_kg)

    def evolve(world, impacts=()):
        return volatiles.evolve(SeededRandom(7, "dated impact"), world, retains_atmosphere=True,
                               ledger=initial, impacts=impacts)

    before = replace(planet, age_years=planet.age_years - 1)
    assert evolve(before, (impact,)) == evolve(before), "a future impact must not change the world"

    snapshot = evolve(planet, (impact,))
    record, climate = snapshot.volatiles, snapshot.climate
    assert snapshot.time_myr == arrival_myr
    assert climate.water_phase == "ice"
    assert record.liquid_since_myr is None
    # One payload covers about 9.52% of an Earth-sized surface at the model's present ocean depth.
    assert {
        "delivered water (kg)": record.h2o.delivered,
        "surface water (kg)": record.h2o.surface,
        "bound water (kg)": record.h2o.bound,
        "ice cover": climate.ice_cover_fraction,
        "ocean cover": climate.ocean_fraction,
        "liquid duration (Gyr)": record.liquid_water_gyr,
    } == pytest.approx({
        "delivered water (kg)": 1.878e20,
        "surface water (kg)": 1.878e20,
        "bound water (kg)": 1.878e20,
        "ice cover": 0.0952,
        "ocean cover": 0.0,
        "liquid duration (Gyr)": 0.0,
    }, rel=0.002)


def test_impact_water_cannot_photolyse_before_it_arrives():
    dry = replace(VENUS.composition, water_coverage=0.0)
    planet = replace(VENUS, age_years=5e6, water_cover=0.0, composition=dry)
    initial = dict.fromkeys(SPECIES, Reservoirs())
    mass = 1e21

    def water_history(arrival_myr):
        impact = Impact(arrival_myr, mass, 0.0, "reservoir", "O",
                        0.5 * mass * planet.escape_m_s**2 / planet.mass_kg)
        return volatiles.evolve(SeededRandom(7, "late water"), planet, retains_atmosphere=True,
                                ledger=initial, impacts=(impact,)).volatiles.h2o

    at_observation = water_history(5.0)
    assert at_observation.atmosphere == pytest.approx(1.878e20, rel=0.002)  # steam, with no time to escape
    assert at_observation.consumed == 0
    assert water_history(4.0).consumed > 0  # one Myr of exposure instead of none


@pytest.mark.slow
def test_the_same_impact_late_leaves_less_air_than_early():
    """An early loss has billions of years of outgassing to make up; a late one does not."""
    def nitrogen(time_myr: float) -> float:
        record = volatiles.evolve(SeededRandom(3, "test"), EARTH, retains_atmosphere=True, ledger=earth_ledger(),
                                  giant_impacts=(giant_impact(time_myr, 0.55),)).volatiles
        assert any(e.kind == "giant_impact" for e in record.events)
        return pressures(record)["N2"]

    assert nitrogen(4400.0) < 0.97 * nitrogen(50.0)


def test_venus_steams_its_oceans_away_and_keeps_its_carbon_in_the_air():
    """Inside the runaway limit the oceans are steam, the star's XUV splits them and hydrogen escapes; with
    no water there is no weathering, so outgassed CO2 builds up in the air."""
    snapshot = volatiles.evolve(SeededRandom(4, "test"), VENUS, retains_atmosphere=True)
    record = snapshot.volatiles
    kinds = {e.kind for e in record.events}
    assert {"runaway", "desiccated"} <= kinds
    assert record.h2o.surface == 0 and record.h2o.atmosphere == 0
    assert record.co2.atmosphere > record.co2.crust
    assert volatiles.partial_pressures_bar({s: record.species(s) for s in SPECIES}, VENUS)["CO2"] > 30
    assert snapshot.climate.surface_temperature_k > 600


def test_a_young_m_dwarf_strips_a_habitable_zone_planet_and_leaves_oxygen():
    """A 0.15 M☉ star stays above its main-sequence brightness for hundreds of Myr (Baraffe et al. 2015), so
    a planet now in its habitable zone spent that time in a runaway under saturated XUV: hydrogen escaped
    and photolytic O2 was left behind (Luger & Barnes 2015), with no life involved."""
    log_l, teff = stellar_history.track_state(0.15, 5e9)
    luminosity = 10**log_l
    planet = volatiles.Planet(volatiles.M_EARTH, 6371.0, 5514.0, teff, luminosity, math.sqrt(luminosity / 0.7), 0.0,
                              0.0, True, 5e9, 0.71, 0.15, volatiles.EARTH_COMPOSITION)
    assert volatiles.in_runaway(planet, 1e7) and not volatiles.in_runaway(planet, 5e9)
    record = volatiles.evolve(SeededRandom(2, "test"), planet, retains_atmosphere=True).volatiles
    assert record.events[0].kind == "runaway"
    assert record.h2o.consumed > 0.5 * volatiles.EARTH_OCEAN_KG
    assert record.o2.produced > 1e20


def test_the_young_sun_was_fainter_and_small_stars_start_bright():
    assert 0.72 < stellar_history.evolution(1.0, 1e9, 4.57e9)[0] < 0.80
    assert stellar_history.evolution(0.1, 1e7, 5e9)[0] > 10


def test_a_locked_planet_freezes_its_water_onto_the_night_side():
    """Dim light and synchronous rotation: the dark hemisphere's ice sheets, thick enough to flow back only
    under geothermal heat (Menou 2013), hold much of the water; a spinning twin has no such trap."""
    def run(locked: bool):
        planet = volatiles.Planet(volatiles.M_EARTH, 6371.0, 5514.0, 3300.0, 0.01, math.sqrt(0.01 / 0.25), 0.0, 0.0,
                                  locked, 5e9, 0.71, 0.3, volatiles.EARTH_COMPOSITION)
        return volatiles.evolve(SeededRandom(3, "test"), planet, retains_atmosphere=True, ledger=earth_ledger()).volatiles

    locked = run(True)
    assert any(e.kind == "water_trapped" for e in locked.events)
    assert locked.h2o.cold_trap > 0.1 * (locked.h2o.surface + locked.h2o.cold_trap)
    assert run(False).h2o.cold_trap == 0


@pytest.mark.slow
def test_oxygenation_requires_continuous_liquid_water_not_total_wet_time():
    def history(delay: float):
        return volatiles.evolve(SeededRandom(1, "test"), EARTH, retains_atmosphere=True, ledger=earth_ledger(),
                                oxygenic_life=(True, delay))

    delayed = history(2.0)
    assert delayed.volatiles.liquid_water_gyr > 2.0  # interrupted by a freeze
    assert delayed.volatiles.liquid_since_myr is not None
    assert delayed.time_myr - delayed.volatiles.liquid_since_myr < 2000.0
    assert not any(e.kind == "oxygenated" for e in delayed.volatiles.events)
    assert "O2" not in dict(delayed.atmosphere.gases)

    alive = history(0.5)
    assert alive.biosphere
    assert any(e.kind == "oxygenated" for e in alive.volatiles.events)
    assert 0.1 < dict(alive.atmosphere.gases)["O2"] < 0.3


def test_an_escaping_planet_keeps_no_air():
    record = volatiles.evolve(SeededRandom(5, "test"), EARTH, retains_atmosphere=False, ledger=earth_ledger()).volatiles
    assert sum(pressures(record).values()) == 0
    assert record.n2.space > 0
