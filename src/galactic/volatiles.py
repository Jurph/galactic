"""Volatile inventories and their history: where a rocky planet's CO2, N2, O2 and water are, and why.

A planet starts with finite inventories, split between its interior and its surface, and the history
runner moves mass between reservoirs over coarse intervals and at dated impacts:

* outgassing returns interior and crustal carbon and nitrogen to the air;
* silicate weathering, which needs liquid water on exposed land, buries CO2 as carbonate;
* CO2 above its frost point at the coldest belt condenses into polar ice (Mars), and sublimes back;
* on a star-locked planet, night-side land can hold water as ice sheets up to the thickness geothermal
  heat melts from below; the rest flows back to the day side;
* a planet beyond the cosmic shoreline loses whatever reaches its air;
* inside the runaway limit the oceans become steam; the star's XUV photolyses it, hydrogen escapes (and
  drags some oxygen), and the oxygen left behind accumulates as O2 until surface oxidation removes it;
* impacts erode the air and deliver their own volatiles, in time order, so the same impact early or late
  in a planet's life leaves a different present.

The climate at each interval comes from energy_balance, which in turn sets weathering, condensation and
whether water is liquid. Evolution returns one present snapshot. Every reservoir is a mass in kg
(model.Reservoirs states the bookkeeping).

Not modelled yet: seafloor weathering (ocean worlds without land never draw CO2 down), stagnant-lid
outgassing, declining interior heat (outgassing is a constant fraction of the stock per year), small
impactors' cumulative erosion, rocky and metallic impactors' volatiles, water delivered by comets, water
lost outside a runaway greenhouse, and the time a runaway spends with a molten surface.

Anchors and sources:
* Earth's carbon, nitrogen and water: Marty (2012, EPSL 313:56, doi:10.1016/j.epsl.2011.10.040), Table 1
  (surface: air + oceans + sediments; bulk mantle). Air: NASA Earth fact sheet.
* Modern CO2 outgassing 7.5 Tmol/yr and the weathering law W ∝ (pCO2)^β e^{k_act ΔT} (1 + k_run ΔT)^0.65,
  β = 0.5, k_act = 0.09 K⁻¹, k_run = 0.045 K⁻¹: Haqq-Misra et al. (2016, ApJ 827:120, eq. 3).
* Impact erosion and impactor retention: Shuvalov (2009) fits as given by Wyatt, Kral & Sinclair (2020,
  MNRAS 491:782, eqs. 5–8); giant impacts: Schlichting, Sari & Yalinewich (2015, Icarus 247:81).
* Impactor volatiles: CI chondrite H, C, N (Lodders 2003, ApJ 591:1220, Table 3) for carbonaceous bodies;
  Wyatt et al. (2020 §3.5.1)'s 20% non-water volatile mass for comets.
* Stellar luminosity and XUV history: stellar_history.py (BHAC15 tracks; Luger & Barnes 2015).
* Water loss and O2 buildup: Luger & Barnes (2015, Astrobiology 15:119, doi:10.1089/ast.2014.1231):
  energy-limited escape (eq. 2), oxygen drag (eqs. 5, 10–12, A6–A9), the diffusion limit through an
  oxygen atmosphere (eq. 13), ε_XUV = 0.30, a 400 K flow and b = 4.8×10¹⁷ (T/K)^0.75 cm⁻¹ s⁻¹ (§2.4.2).
  Earth's surface O2 sinks, 2.21×10¹³ mol/yr (Catling 2014, as quoted in their §2.5.1).
* Night-side ice sheets: Menou (2013, ApJ 774:51, doi:10.1088/0004-637X/774/1/51, eq. 5): basal melting
  caps a sheet at h = (A/F) ln(T_melt/T_s), A = 651 W/m, T_melt ≈ 260 K, F ≈ 0.09 W/m² (Earth's
  geothermal flux, his value). Ocean worlds do not strand their water: winds and ocean heat keep
  night-side sea ice to tens of metres (Yang et al. 2014, ApJL 796:L22, doi:10.1088/2041-8205/796/2/L22),
  so only the land share of the night side holds sheets.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Protocol

from . import energy_balance as eb
from . import procgen as pg
from . import radiation
from . import stellar_history
from .atmospheres import RUNAWAY_GREENHOUSE, habitable_flux
from .bombardment import VARIETY_DENSITY, Impact
from .climate import ROCK_SOLIDUS_K, climate_from_balance, ocean_fraction_from_balance
from .model import Atmosphere, Climate, Composition, Reservoirs, Spin, VolatileEvent, Volatiles
from .surface import REWORKING_GYR, admixture, cover_materials
from .procgen import SeededRandom

G = 6.674e-11
M_EARTH = 5.972e24
R_EARTH_M = 6.371e6
EARTH_AREA_M2 = 4 * math.pi * R_EARTH_M**2
EARTH_IRRADIANCE_W_M2 = 1361.0
K_BOLTZMANN = 1.380649e-23
HYDROGEN_KG = 1.6735e-27
MOLAR_KG = {"CO2": 0.04401, "N2": 0.028014, "O2": 0.031998, "H2O": 0.018015}
SPECIES = ("CO2", "N2", "O2", "H2O")  # also the gases of the air (water as steam)

# Earth inventories per kg of planet (Marty 2012 Table 1; mol → kg of the molecule).
EARTH_SURFACE_CO2 = 1.29e-3 * MOLAR_KG["CO2"]  # 1.29e-6 mol C per g of Earth → kg CO2 per kg
EARTH_MANTLE_CO2 = 2.55e23 * MOLAR_KG["CO2"] / M_EARTH  # bulk mantle C, 2.5 ± 1.0 × 10²³ mol
EARTH_SURFACE_N2 = 5.98e-5 * MOLAR_KG["N2"] / 2  # 5.98e-8 mol N per g; two N per N2
EARTH_MANTLE_N2 = 3.6e20 * MOLAR_KG["N2"] / 2 / M_EARTH  # silicate-Earth N, 3.6 ± 1.8 × 10²⁰ mol
EARTH_OCEAN_KG = 1.4e21  # NASA hydrosphere
EARTH_OCEAN_COVER = 0.71
EARTH_O2_COLUMN_KG_M2 = 0.2314 * 5.1e18 / EARTH_AREA_M2  # 23.1% of the air's 5.1e18 kg, by mass
# Earth's bulk composition in the catalog (data/milkyway-v005.xml), and how long it has had liquid water:
# 4.4 Gyr, from the oldest zircons (Wilde et al. 2001, Nature 409:175, doi:10.1038/35051550). Present Earth
# is built from these with the same rules as any planet, so its land is what those rules give it.
EARTH_COMPOSITION = Composition(iron=0.32, ice=0.0, water_coverage=0.71, carbon=0.0, organic_haze=0.0,
                                sulfur=0.0, has_methane=False)
EARTH_LIQUID_WATER_GYR = 4.4
# Planet-to-planet spread of carbon and nitrogen per unit mass: unmeasured beyond the Solar System, so a
# design prior (log-uniform over this factor either way), not a fit.
VOLATILE_SPREAD = 3.0

OUTGASSING_MOL_YR = 7.5e12  # Earth's CO2, Haqq-Misra et al. 2016 §2.1
# Outgassing as a fraction of the carbon in the interior and crust per year: Earth's rate over its stock.
OUTGASSING_RATE_PER_YR = OUTGASSING_MOL_YR * MOLAR_KG["CO2"] / ((EARTH_MANTLE_CO2 + EARTH_SURFACE_CO2) * M_EARTH)
WEATHERING_BETA, WEATHERING_ACTIVATION_K, WEATHERING_RUNOFF_K = 0.5, 0.09, 0.045
EARTH_PREINDUSTRIAL_CO2_BAR = 2.8e-4

# Impactor volatile mass fractions by composition class. CI chondrite (Lodders 2003): H 2.10%, C 3.52%,
# N 0.294% by mass, as H2O, CO2 and N2. Comets: Wyatt et al.'s adopted 20% non-water volatiles, counted as
# CO2. Rocky and metallic vagrants deliver nothing until their inventories are sourced.
IMPACTOR_VOLATILES = {
    "O": {"H2O": 0.02102 * 18.015 / 2.016, "CO2": 0.03518 * 44.01 / 12.011, "N2": 0.00294},
    "I": {"CO2": 0.20},
}
FIRST_STEP_MYR = 10.0
STEPS = 24
LIQUID_TRACE = 0.01  # liquid-water area that counts as "surface water is liquid"
# Escape during a runaway greenhouse (Luger & Barnes 2015 §2.4 and §3).
XUV_EFFICIENCY = 0.30
ESCAPE_FLOW_K = 400.0
DIFFUSION_B = 4.8e19 * ESCAPE_FLOW_K**0.75  # H–O binary diffusion coefficient, m⁻¹ s⁻¹ (4.8e17 cm⁻¹ s⁻¹ ×100)
ESCAPE_SUBSTEPS = 16
# Surface O2 sinks: Earth's, 2.21e13 mol/yr (Catling 2014 via Luger & Barnes §2.5.1), scaled with a
# planet's outgassing relative to Earth's (most of the sink is weathering and volcanic reducing gases).
EARTH_O2_SINK_KG_YR = 2.21e13 * MOLAR_KG["O2"]
# Night-side ice sheets (Menou 2013 eq. 5): conductivity k = A/T; basal melting caps the thickness.
ICE_CONDUCTIVITY_A = 651.0  # W/m
ICE_MELT_K = 260.0
GEOTHERMAL_W_M2 = 0.09
ICE_DENSITY = 917.0  # kg/m³, ice Ih


# Atmosphere classes for renderers and the finder, from the present gas mix.
NO_AIR_BAR = 1e-5  # below this the air is an exosphere (the Moon, Mercury)
THICK_CO2_BAR = 10.0


def _air(ledger: dict[str, Reservoirs], planet: Planet, surface_temperature_k: float) -> Atmosphere:
    pressures = partial_pressures_bar(ledger, planet)
    total = sum(pressures.values())
    if total < NO_AIR_BAR:
        return Atmosphere("NONE", 0.0, 0.0, 0.0, 0.0)
    share = {s: p / total for s, p in pressures.items()}
    if share["H2O"] >= 0.5:
        kind = "H2O"  # a runaway greenhouse's steam
    elif share["CO2"] >= 0.5:
        kind = "CO2_THICK" if total >= THICK_CO2_BAR else "CO2_THIN"
    elif share["O2"] >= 0.5:
        kind = "O2"
    elif share["O2"] >= 0.05:
        kind = "N2_O2"
    else:
        kind = "N2"
    molecular = sum(share[s] * MOLAR_KG[s] * 1000 for s in share)
    scale_height = pg.calculate_scale_height_km(surface_temperature_k, molecular, planet.gravity)
    return Atmosphere(kind, total, molecular, scale_height, pg.calculate_atmosphere_height_km(scale_height, total),
                      gases=tuple((s, p) for s, p in pressures.items() if p > 0))


class SpinTrack(Protocol):
    """Spin evolution the history drives: tides under the air and oceans of the moment, and giant impacts."""

    def advance(self, spin: Spin, years: float, atmosphere: Atmosphere, ocean_fraction: float,
                flux_w_m2: float) -> Spin: ...

    def kick(self, spin: Spin, impact: Impact) -> Spin: ...


@dataclass(frozen=True, slots=True)
class Planet:
    """The fixed physical facts the history needs."""

    mass_kg: float
    radius_km: float
    density_kg_m3: float
    star_temperature_k: float
    luminosity_solar: float  # present
    distance_au: float
    eccentricity: float
    axial_tilt_deg: float
    locked: bool
    age_years: float
    water_cover: float  # initial surface water, as ocean area fraction at Earth's ocean depth
    star_mass_msun: float
    composition: Composition
    # The crust's state of the moment (surface.crust_rocks): how long water has been liquid, and whether the
    # surface is molten. Fresh basaltic crust at formation.
    liquid_water_gyr: float = 0.0
    molten: bool = False
    # A white dwarf's planet lived first around its progenitor, on an orbit narrower by the mass the star
    # later lost (stellar_history.RemnantHost); None around a main-sequence star.
    host: stellar_history.RemnantHost | None = None

    def ground(self, ledger: dict[str, Reservoirs], ocean_fraction: float, water: bool) -> eb.Ground:
        """What the energy balance sees of the surface: the bare land's materials and the minerals mixed
        through its rock (ice and snow are the balance's own)."""
        oxidizing = ledger["O2"].atmosphere > 0 or ledger["H2O"].surface > 0
        cover = cover_materials(self.composition, oxidizing=oxidizing, cold=False, molten=self.molten,
                                tidal_heating_io=0.0, liquid_water_gyr=self.liquid_water_gyr, exposed_core=False)
        mixed = admixture(self.composition, oxidizing=oxidizing, cold=False)
        return eb.Ground(ocean_fraction=ocean_fraction, land=tuple(cover.items()), water=water,
                         admix=tuple(mixed.items()))

    @property
    def area_m2(self) -> float:
        return 4 * math.pi * (self.radius_km * 1000) ** 2

    @property
    def gravity(self) -> float:
        return G * self.mass_kg / (self.radius_km * 1000) ** 2

    @property
    def escape_m_s(self) -> float:
        return math.sqrt(2 * G * self.mass_kg / (self.radius_km * 1000))

    def water_kg(self, cover: float) -> float:
        return cover / EARTH_OCEAN_COVER * EARTH_OCEAN_KG * self.area_m2 / EARTH_AREA_M2

    def cover(self, water_kg: float) -> float:
        return min(1.0, water_kg / (EARTH_OCEAN_KG * self.area_m2 / EARTH_AREA_M2) * EARTH_OCEAN_COVER)


def partial_pressures_bar(ledger: dict[str, Reservoirs], planet: Planet) -> dict[str, float]:
    """Partial pressures of the air's gases (steam included): column weight g·M/A shared by mole fraction."""
    masses = {s: ledger[s].atmosphere for s in SPECIES}
    total_kg = sum(masses.values())
    if total_kg <= 0:
        return {s: 0.0 for s in masses}
    pressure = planet.gravity * total_kg / planet.area_m2 / 1e5
    moles = {s: m / MOLAR_KG[s] for s, m in masses.items()}
    n = sum(moles.values())
    return {s: pressure * moles[s] / n for s in masses}


def bar_to_kg(pressure_bar: float, species: str, planet: Planet, ledger: dict[str, Reservoirs]) -> float:
    """Atmospheric mass of a species at a partial pressure, holding the others' moles fixed."""
    others = {s: ledger[s].atmosphere / MOLAR_KG[s] for s in SPECIES if s != species}
    other_mass = sum(ledger[s].atmosphere for s in SPECIES if s != species)
    n_other = sum(others.values())
    # p_s = (g/A)(M_s + M_o)·n_s/(n_s + n_o); solve for n_s by bisection (monotone in n_s).
    k = planet.gravity / planet.area_m2 / 1e5
    low, high = 0.0, max(1.0, pressure_bar / k / MOLAR_KG[species] * 10)
    for _ in range(80):
        n = (low + high) / 2
        p = k * (n * MOLAR_KG[species] + other_mass) * n / (n + n_other) if n + n_other > 0 else 0.0
        if p < pressure_bar:
            low = n
        else:
            high = n
    return (low + high) / 2 * MOLAR_KG[species]


def luminosity_at(planet: Planet, time_years: float) -> float:
    """The host's luminosity then: its present one times the BHAC15 track's ratio of then to now; around a
    white dwarf, its progenitor's and then its own (``RemnantHost.light``)."""
    if (host := planet.host) is not None:
        luminosity, _ = host.light(time_years)
        return luminosity if host.on_main_sequence(time_years) else (
            planet.luminosity_solar * luminosity / host.light(planet.age_years)[0])
    ratio, _ = stellar_history.evolution(planet.star_mass_msun, time_years, planet.age_years)
    return planet.luminosity_solar * ratio


def star_temperature_at(planet: Planet, time_years: float) -> float:
    if (host := planet.host) is not None:
        _, temperature = host.light(time_years)
        return temperature if host.on_main_sequence(time_years) else (
            planet.star_temperature_k * temperature / host.light(planet.age_years)[1])
    _, ratio = stellar_history.evolution(planet.star_mass_msun, time_years, planet.age_years)
    return planet.star_temperature_k * ratio


def distance_at(planet: Planet, time_years: float) -> float:
    return planet.distance_au * (planet.host.distance_scale(time_years) if planet.host is not None else 1.0)


def xuv_fraction_at(planet: Planet, time_years: float) -> float:
    if planet.host is not None:
        return planet.host.xuv_fraction(time_years)
    return stellar_history.xuv_fraction(planet.star_mass_msun, time_years)


def flux_w_m2(planet: Planet, time_years: float) -> float:
    eccentric = 1 / math.sqrt(1 - min(planet.eccentricity, 0.99) ** 2)  # orbit-averaged flux
    return EARTH_IRRADIANCE_W_M2 * luminosity_at(planet, time_years) / distance_at(planet, time_years)**2 * eccentric


def in_runaway(planet: Planet, time_years: float) -> bool:
    """Starlight beyond the runaway-greenhouse limit (Kopparapu et al. 2013) for the star of the moment."""
    limit = habitable_flux(star_temperature_at(planet, time_years), RUNAWAY_GREENHOUSE)
    return flux_w_m2(planet, time_years) / EARTH_IRRADIANCE_W_M2 > limit


# ---------------------------------------------------------------------------------------------------------
# Climate at one moment
# ---------------------------------------------------------------------------------------------------------
GREY_ABSORBER_PER_BAR = {"CO2": 1.5, "N2": 0.2, "O2": 0.2, "H2O": 1.5}  # climate.ABSORBER_PER_BAR, per gas
THICK_CO2_DECK_BAR = 10.0  # CO2-dominated air this thick holds a Venus-like acid cloud deck
VENUS_DECK_ALBEDO = 0.75  # generate.CLOUD_DECK_ALBEDO["CO2_THICK"]
STEAM_DECK_ALBEDO = 0.7  # generate.CLOUD_DECK_ALBEDO["H2O"]


def climate_now(planet: Planet, ledger: dict[str, Reservoirs], flux: float, start: tuple[float, ...] | float,
                ) -> eb.Balance:
    pressures = partial_pressures_bar(ledger, planet)
    total = sum(pressures.values())
    cover = planet.cover(ledger["H2O"].surface)
    from .climate import WATER_TRIPLE_POINT_BAR, water_boiling_point_k
    liquid_possible = total >= WATER_TRIPLE_POINT_BAR
    ground = planet.ground(ledger, ocean_fraction=cover if liquid_possible else 0.0, water=cover > 0.001)
    geometry = eb.geometry(locked=planet.locked, axial_tilt_deg=planet.axial_tilt_deg)
    diffusion = eb.diffusion_w_m2_k(locked=planet.locked, pressure_bar=total, partial_bar=pressures)
    co2_dominated = total > 0 and pressures["CO2"] / total >= 0.5 and cover <= 0.001  # sulfur dissolves in oceans
    acid_deck = VENUS_DECK_ALBEDO if co2_dominated and total >= THICK_CO2_DECK_BAR else None
    # Steam is in no table; dry CO2 air deeper than the tables is Venus-like, beyond their CO2 axis and its
    # opacity, and stays with the grey model calibrated on Venus.
    venus_like = acid_deck is not None and total > radiation.TABLE_TOP_BAR
    column = None if pressures["H2O"] > 0 or venus_like else radiation.column(
        planet.star_temperature_k, n2_bar=pressures["N2"], o2_bar=pressures["O2"], co2_bar=pressures["CO2"],
        gravity_m_s2=planet.gravity, deck_albedo=acid_deck)
    if column is not None:
        low, high = column.temperature_range_k
        boil = water_boiling_point_k(total) if cover > 0.001 else None
        if boil is not None:
            # Oceans on the ground put the surface at or below boiling. A hotter start, left over from a steam
            # or grey interval, would land the solve on the tables' hot moist branch instead.
            start = min(start, boil) if isinstance(start, float) else tuple(min(t, boil) for t in start)
        balance = eb.solve(column, flux_w_m2=flux, star_temperature_k=planet.star_temperature_k, ground=ground,
                           geometry_=geometry, diffusion=diffusion, start_k=start)
        if low <= balance.mean_k <= high:
            return balance
    deck = STEAM_DECK_ALBEDO if total > 0 and pressures["H2O"] / total >= 0.5 else acid_deck
    grey = eb.GreyRadiation(
        dry_optical_depth=sum(GREY_ABSORBER_PER_BAR[s] * p for s, p in pressures.items()),
        wet=min(1.0, cover / 0.5) if liquid_possible and cover > 0.02 else 0.0, cloud_deck_albedo=deck)
    return eb.solve(grey, flux_w_m2=flux, star_temperature_k=planet.star_temperature_k, ground=ground,
                    geometry_=geometry, diffusion=diffusion, start_k=start)


def _liquid_fraction(balance: eb.Balance, planet: Planet, ledger: dict[str, Reservoirs]) -> float:
    cover = planet.cover(ledger["H2O"].surface)
    if not cover:
        return 0.0
    return ocean_fraction_from_balance(balance, cover, sum(partial_pressures_bar(ledger, planet).values()))


# ---------------------------------------------------------------------------------------------------------
# Processes
# ---------------------------------------------------------------------------------------------------------
def _land_factor(balance: eb.Balance, boiling_k: float) -> float:
    """Area mean over liquid-water belts of the weathering temperature factor (Haqq-Misra et al. eq. 3)."""
    weights = balance.geometry.weights
    total = 0.0
    for w, t in zip(weights, balance.temperatures_k):
        if eb.WATER_FREEZE_K < t < boiling_k:
            dt = t - 288.0
            total += w * math.exp(WEATHERING_ACTIVATION_K * dt) * (1 + WEATHERING_RUNOFF_K * dt) ** 0.65
    return total / sum(weights)


_EARTH_CAPACITY: list[float] = []


def earth_weathering_capacity() -> float:
    """Earth's land factor under its calibrated present climate, times its land share (0.29)."""
    if not _EARTH_CAPACITY:
        planet = Planet(M_EARTH, 6371.0, 5514.0, 5772.0, 1.0, 1.0, 0.0167, 23.44, False, 4.57e9, EARTH_OCEAN_COVER,
                        1.0, EARTH_COMPOSITION, liquid_water_gyr=EARTH_LIQUID_WATER_GYR)
        ledger = {s: Reservoirs() for s in SPECIES}
        ledger["N2"] = Reservoirs(atmosphere=0.755 * 5.1e18)
        ledger["O2"] = Reservoirs(atmosphere=0.2314 * 5.1e18)
        ledger["H2O"] = Reservoirs(surface=EARTH_OCEAN_KG)
        ledger["CO2"] = Reservoirs(atmosphere=bar_to_kg(EARTH_PREINDUSTRIAL_CO2_BAR, "CO2", planet, ledger))
        balance = climate_now(planet, ledger, EARTH_IRRADIANCE_W_M2, 288.0)
        _EARTH_CAPACITY.append((1 - EARTH_OCEAN_COVER) * _land_factor(balance, 373.15))
    return _EARTH_CAPACITY[0]


def weathering_kg_yr(ledger: dict[str, Reservoirs], planet: Planet, balance: eb.Balance) -> float:
    """Silicate weathering on land with liquid water: W⊕ · (A/A⊕) · land factor/Earth's · (pCO2/pCO2⊕)^β,
    where W⊕ is Earth's outgassing (the present steady state)."""
    from .climate import water_boiling_point_k
    if ledger["H2O"].surface <= 0:
        return 0.0
    pressures = partial_pressures_bar(ledger, planet)
    boil = water_boiling_point_k(sum(pressures.values()))
    if boil is None or pressures["CO2"] <= 0:
        return 0.0
    land = 1 - planet.cover(ledger["H2O"].surface)
    capacity = land * _land_factor(balance, boil) / earth_weathering_capacity()
    earth_kg_yr = OUTGASSING_MOL_YR * MOLAR_KG["CO2"] * planet.area_m2 / EARTH_AREA_M2
    return earth_kg_yr * capacity * (pressures["CO2"] / EARTH_PREINDUSTRIAL_CO2_BAR) ** WEATHERING_BETA


WARM_START_K = 290.0  # reference profiles for the two climate branches (eb.solve relaxes from these)
COLD_START_K = 230.0


def _carbon_step(ledger: dict[str, Reservoirs], planet: Planet, flux: float, was_liquid: bool, years: float,
                 escaping: bool) -> tuple[dict[str, Reservoirs], eb.Balance, bool]:
    """One interval of outgassing, weathering and burial; returns the ledger, the climate at its end, and
    whether the planet sits at the snowball threshold (carbonate–silicate limit cycles).

    A frozen (or boiling) surface does not weather, so CO2 accumulates until the surface thaws. Once water
    is liquid, weathering re-balances CO2 within ~1 Myr, much faster than an interval, so the air ends at
    the pressure where weathering under the climate it produces equals outgassing. If no warm climate
    survives at that pressure, the planet cycles between snowball and thaw (Haqq-Misra et al. 2016) and
    spends most of its time frozen, so the interval ends frozen just short of the thaw. Climates on the
    frozen and thawed branches relax from fixed cold and warm reference profiles."""
    co2, n2 = ledger["CO2"], ledger["N2"]
    stock = co2.interior + co2.crust
    outgas = OUTGASSING_RATE_PER_YR * stock  # kg/yr
    from_interior = co2.interior / stock if stock > 0 else 1.0
    n2_out = OUTGASSING_RATE_PER_YR * n2.interior * years
    atm0 = co2.atmosphere
    top = atm0 + outgas * years
    memo: dict[tuple[float, float], tuple[float, eb.Balance, int]] = {}

    def state(atm: float) -> dict[str, Reservoirs]:
        return {**ledger, "CO2": replace(co2, atmosphere=atm),
                "N2": replace(n2, atmosphere=n2.atmosphere + (0.0 if escaping else n2_out))}

    def at(atm: float, start: float) -> tuple[float, eb.Balance, int]:
        """Weathering, climate, and phase (-1 frozen, 0 liquid, +1 too hot for liquid) at a CO2 mass."""
        key = (atm, start)
        if key not in memo:
            s = state(atm)
            balance = climate_now(planet, s, flux, start)
            if _liquid_fraction(balance, planet, s) > LIQUID_TRACE:
                phase = 0
            else:
                phase = -1 if balance.mean_k < eb.WATER_FREEZE_K else 1
            memo[key] = (weathering_kg_yr(s, planet, balance), balance, phase)
        return memo[key]

    threshold = False
    end_start = WARM_START_K
    if escaping or ledger["H2O"].surface <= 0 or outgas <= 0:
        atm_end = 0.0 if escaping else top
        end_start = COLD_START_K
    else:
        atm, remaining = atm0, years
        warm = was_liquid
        if not warm:  # frozen: does accumulating CO2 thaw the surface within the interval?
            thaw = _first(lambda a: at(a, COLD_START_K)[2] >= 0, max(atm, top * 1e-6), top)
            if thaw is not None and at(thaw, COLD_START_K)[2] == 0:
                remaining -= max(0.0, thaw - atm) / outgas
                atm, warm = max(atm, thaw), True
        if not warm:
            atm_end, end_start = top, COLD_START_K
        else:
            # Warm branch: bisect for weathering = outgassing; a frozen state needs more CO2, a boiling one
            # less.
            high = atm + outgas * remaining
            low = max(min(atm, high) * 1e-4, high * 1e-9, 1e-3)
            for _ in range(12):
                mid = math.sqrt(low * high)
                w, _, phase = at(mid, WARM_START_K)
                if phase < 0 or (phase == 0 and w < outgas):
                    low = mid
                else:
                    high = mid
            below, above = at(low, WARM_START_K)[2], at(high, WARM_START_K)[2]
            if above > 0:  # boiling before weathering balances outgassing: the air keeps filling
                atm_end = atm + outgas * remaining
            elif below < 0:  # balance only at the freeze: weathering pulls the planet back into ice
                threshold = True
                atm_end, end_start = low, COLD_START_K
            elif atm > high:  # a warm balance: drawdown, unless weathering is too slow to finish in time
                atm_end = max(high, atm - (at(atm, WARM_START_K)[0] - outgas) * remaining)
            else:
                atm_end = min(high, atm + outgas * remaining)
    buried = max(0.0, top - atm_end) if not escaping else 0.0
    outgassed = outgas * years
    out = {**ledger,
           "CO2": replace(co2, interior=max(0.0, co2.interior - outgassed * from_interior),
                          crust=max(0.0, co2.crust - outgassed * (1 - from_interior)) + buried,
                          atmosphere=atm_end, space=co2.space + (top if escaping else 0.0)),
           "N2": replace(n2, interior=n2.interior - n2_out,
                         atmosphere=0.0 if escaping else n2.atmosphere + n2_out,
                         space=n2.space + (n2.atmosphere + n2_out if escaping else 0.0))}
    cached = memo.get((atm_end, end_start))
    balance = cached[1] if cached else climate_now(planet, out, flux, end_start)
    return out, balance, threshold


def _first(test, low: float, high: float) -> float | None:
    """Smallest value in [low, high] passing a monotone test: doubling scan, then log bisection."""
    previous, value = low, low
    while not test(value):
        if value >= high:
            return None
        previous, value = value, min(high, value * 2)
    if value == low:
        return low
    for _ in range(8):
        mid = math.sqrt(previous * value)
        if test(mid):
            value = mid
        else:
            previous = mid
    return value


def _condense(ledger: dict[str, Reservoirs], planet: Planet, balance: eb.Balance) -> dict[str, Reservoirs]:
    """CO2 above saturation at the coldest belt freezes out; polar CO2 ice sublimes back below it."""
    from .climate import CO2_LATENT_OVER_R_K, CO2_SUBLIMATION_K_AT_1ATM
    coldest = min(balance.temperatures_k)
    saturation = 1.01325 * math.exp(CO2_LATENT_OVER_R_K * (1 / CO2_SUBLIMATION_K_AT_1ATM - 1 / coldest))
    co2 = ledger["CO2"]
    pressure = partial_pressures_bar(ledger, planet)["CO2"]
    if math.isclose(pressure, saturation, rel_tol=1e-4, abs_tol=1e-10):
        return ledger
    if pressure > saturation:
        keep = bar_to_kg(saturation, "CO2", planet, ledger)
        return {**ledger, "CO2": replace(co2, atmosphere=keep, cold_trap=co2.cold_trap + co2.atmosphere - keep)}
    if co2.cold_trap > 0:
        moved = min(co2.cold_trap, max(0.0, bar_to_kg(saturation, "CO2", planet, ledger) - co2.atmosphere))
        if moved > 0:
            return {**ledger, "CO2": replace(co2, atmosphere=co2.atmosphere + moved, cold_trap=co2.cold_trap - moved)}
    return ledger


def _equilibrate_co2(
    ledger: dict[str, Reservoirs], planet: Planet, flux: float, balance: eb.Balance,
) -> tuple[dict[str, Reservoirs], eb.Balance]:
    """Follow the current climate branch as CO2 moves between air and frost."""
    for _ in range(12):  # bound work at branch transitions; every returned balance matches its ledger
        exchanged = _condense(ledger, planet, balance)
        if exchanged is ledger:
            break
        ledger = exchanged
        balance = climate_now(planet, ledger, flux, balance.temperatures_k)
    return ledger, balance


def _night_side_capacity_kg(planet: Planet, balance: eb.Balance, liquid_kg: float) -> float:
    """Water a locked planet's night-side land holds as ice sheets: belts below the melting point, each
    sheet as thick as basal melting allows (Menou 2013 eq. 5), on the land share of the belt."""
    if not planet.locked:
        return 0.0
    land = 1 - planet.cover(liquid_kg)
    weights = balance.geometry.weights
    total = sum(weights)
    column = sum(w * math.log(ICE_MELT_K / t) for w, t in zip(weights, balance.temperatures_k) if t < ICE_MELT_K)
    return planet.area_m2 * land * column / total * ICE_CONDUCTIVITY_A / GEOTHERMAL_W_M2 * ICE_DENSITY


def _trap_water(run: _Run, balance: eb.Balance, time_myr: float) -> None:
    """Share a locked planet's water between the day-side ocean and night-side ice sheets; a rotating
    planet's sheets flow back into its ocean."""
    water = run.ledger["H2O"]
    total = water.surface + water.cold_trap
    if total <= 0 or water.atmosphere > 0:
        return
    trapped = 0.0
    for _ in range(6):  # the ocean's area sets how much land the sheets can cover: a few passes converge
        trapped = min(total, _night_side_capacity_kg(run.planet, balance, total - trapped))
    run.ledger["H2O"] = replace(water, surface=total - trapped, cold_trap=trapped)
    if trapped > 0.5 * total and not any(e.kind == "water_trapped" for e in run.events):
        run.events.append(VolatileEvent(time_myr, "water_trapped",
                                        "most of the water froze into ice sheets on the night side"))


def _impact(ledger: dict[str, Reservoirs], planet: Planet, impact: Impact, giant: bool, surface_k: float,
            ) -> tuple[dict[str, Reservoirs], float]:
    """Erode the air and deliver the impactor's volatiles; returns the ledger and the fraction of air lost."""
    air = sum(ledger[s].atmosphere for s in SPECIES)
    speed = math.sqrt(2 * impact.specific_energy_j_kg * planet.mass_kg / impact.impactor_mass_kg)
    escape = planet.escape_m_s
    retained = 1.0
    if giant:  # Schlichting et al. 2015, isothermal atmosphere: global shock loss
        x = speed * impact.impactor_mass_kg / (escape * planet.mass_kg)
        lost_fraction = min(1.0, max(0.0, 0.4 * x + 1.4 * x**2 - 0.8 * x**3))
        delivered: dict[str, float] = {}
    else:
        density = VARIETY_DENSITY.get(impact.variety, 2700.0)
        diameter = (6 * impact.impactor_mass_kg / (math.pi * density)) ** (1 / 3)
        lost_fraction = 0.0
        ratio2 = (speed / escape) ** 2
        if air > 0 and ratio2 > 1:
            molecular = _mean_molecular_kg(ledger)
            scale_height = K_BOLTZMANN * surface_k / (molecular * planet.gravity)
            pressure_pa = planet.gravity * air / planet.area_m2
            rho0 = pressure_pa * molecular / (K_BOLTZMANN * surface_k)
            eta = ((diameter / scale_height) ** 3 * (ratio2 - 1) * density * planet.density_kg_m3
                   / (rho0 * (density + planet.density_kg_m3)))
            log_eta = math.log10(eta) if eta > 0 else -math.inf
            if log_eta >= 6:
                log_chi = 0.4746 - 0.6438 * log_eta
            elif log_eta > -2:
                log_chi = (-6.375 + 5.239 * log_eta - 2.121 * log_eta**2 + 0.397 * log_eta**3
                           - 0.037 * log_eta**4 + 0.0013 * log_eta**5)
            else:
                log_chi = -math.inf
            loss_kg = impact.impactor_mass_kg * (ratio2 - 1) * 10**log_chi if log_chi > -math.inf else 0.0
            lost_fraction = min(1.0, loss_kg / air)
            velocity_ratio = speed / escape
            if eta > 1000:
                chi_pr = min(0.14 * (planet.density_kg_m3 / density) * velocity_ratio, 1.0)
            elif eta > 10:
                chi_pr = min(0.07 * (planet.density_kg_m3 / density) * velocity_ratio * (log_eta - 1), 1.0)
            else:
                chi_pr = 0.0
            retained = 1 - chi_pr
        delivered = {s: f * impact.impactor_mass_kg * retained for s, f in IMPACTOR_VOLATILES.get(impact.variety, {}).items()}
    out = dict(ledger)
    for s in SPECIES:
        r = out[s]
        gone = r.atmosphere * lost_fraction
        add = delivered.get(s, 0.0)
        # Water lands in the surface reservoir; steam is handled by the phase evolution.
        water = add if s == "H2O" else 0.0
        out[s] = replace(r, atmosphere=r.atmosphere - gone + (0.0 if s == "H2O" else add),
                         surface=r.surface + water, space=r.space + gone, delivered=r.delivered + add)
    return out, lost_fraction


def _mean_molecular_kg(ledger: dict[str, Reservoirs]) -> float:
    moles = sum(ledger[s].atmosphere / MOLAR_KG[s] for s in SPECIES)
    mass = sum(ledger[s].atmosphere for s in SPECIES)
    return (mass / moles) / 6.02214076e23 if moles > 0 else 0.029 / 6.02214076e23


# ---------------------------------------------------------------------------------------------------------
# The history
# ---------------------------------------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class PlanetSnapshot:
    """One observation of an evolved rocky planet; projections are made from its final solve and ledger."""

    time_myr: float
    volatiles: Volatiles
    atmosphere: Atmosphere
    composition: Composition
    climate: Climate
    spin: Spin
    balance: eb.Balance  # native solver grid for radiative diagnostics
    biosphere: bool

    @property
    def albedo(self) -> float:
        return self.balance.planetary_albedo


@dataclass(slots=True)
class _Run:
    planet: Planet  # with the spin of the moment
    ledger: dict[str, Reservoirs]
    spin: Spin
    events: list[VolatileEvent] = field(default_factory=list)
    liquid_since: float | None = None
    life: bool = False  # the biosphere layer: oxygenic photosynthesis has begun
    balance: eb.Balance | None = None
    spin_time_myr: float = 0.0
    runaway_steam: bool = False  # the steam in the air was raised by a runaway, not by a hot greenhouse

    def follow(self, track: SpinTrack | None, time_myr: float) -> None:
        """Advance the spin to ``time_myr`` under the present air and oceans, and let the planet turn with it."""
        if track is not None and time_myr > self.spin_time_myr:
            temperature = self.balance.mean_k if self.balance else 288.0
            ocean = _liquid_fraction(self.balance, self.planet, self.ledger) if self.balance else 0.0
            self.spin = track.advance(self.spin, (time_myr - self.spin_time_myr) * 1e6,
                                      _air(self.ledger, self.planet, temperature), ocean,
                                      flux_w_m2(self.planet, time_myr * 1e6))
        self.spin_time_myr = max(self.spin_time_myr, time_myr)
        self.planet = replace(self.planet, axial_tilt_deg=self.spin.axial_tilt_deg,
                              locked=self.spin.tidal_lock == "star")


def initial_ledger(rng: SeededRandom, planet: Planet) -> dict[str, Reservoirs]:
    """Earth's carbon and nitrogen per unit mass, spread by an unmeasured factor. The surface share of each
    starts outside the mantle, as Earth's does today. Where oceans condense (water, and starlight below the
    runaway limit) the early degassed CO2 starts as seafloor carbonate: water and fresh crust bury it
    within 10–100 Myr of the magma ocean (Sleep & Zahnle 2001, JGR 106:1373), before this history's first
    interval ends. Elsewhere it stays in the air until a runaway ends (see _steam)."""
    m = planet.mass_kg

    def spread() -> float:
        return math.exp(rng.uniform(-math.log(VOLATILE_SPREAD), math.log(VOLATILE_SPREAD)))

    carbon, nitrogen = spread(), spread()
    surface_co2 = EARTH_SURFACE_CO2 * m * carbon
    wet = planet.water_cover > 0 and not in_runaway(planet, FIRST_STEP_MYR * 1e6)
    return {
        "CO2": Reservoirs(interior=EARTH_MANTLE_CO2 * m * carbon, atmosphere=0.0 if wet else surface_co2,
                          crust=surface_co2 if wet else 0.0),
        "N2": Reservoirs(interior=EARTH_MANTLE_N2 * m * nitrogen, atmosphere=EARTH_SURFACE_N2 * m * nitrogen),
        "O2": Reservoirs(),
        "H2O": Reservoirs(surface=planet.water_kg(planet.water_cover)),
    }


def evolve(
    rng: SeededRandom, planet: Planet, *, retains_atmosphere: bool, impacts: tuple[Impact, ...] = (),
    giant_impacts: tuple[Impact, ...] = (), ledger: dict[str, Reservoirs] | None = None,
    oxygenic_life: tuple[bool, float] = (False, math.inf), spin: Spin | None = None,
    spin_track: SpinTrack | None = None,
) -> PlanetSnapshot:
    """Run a rocky planet from formation to one completed observation at its present age.

    ``oxygenic_life`` is (life arises, delay in Gyr from continuous surface liquid to an oxygenated air):
    the biosphere layer, off unless the caller asks. With a ``spin_track`` the spin evolves under the air
    and oceans of each interval and giant impacts kick it; climate then follows the tilt and tidal lock of
    the moment. Without one, ``planet``'s tilt and lock hold throughout.
    """
    if spin is None:
        spin = Spin(24.0, planet.axial_tilt_deg, 0.0, "star" if planet.locked else "none")
    run = _Run(planet, dict(ledger or initial_ledger(rng, planet)), spin)
    run.follow(None, 0.0)
    age_myr = planet.age_years / 1e6
    escaping = not retains_atmosphere
    if escaping:
        run.events.append(VolatileEvent(0.0, "escape", "stellar XUV strips whatever reaches the air"))
    start = min(FIRST_STEP_MYR, age_myr)
    edges = {start * (age_myr / start) ** (i / STEPS) for i in range(STEPS)} if age_myr > start else set()
    edges.add(age_myr)
    edges.update(i.time_myr for i in giant_impacts if i.time_myr <= age_myr)
    if planet.host is not None and start < planet.host.main_sequence_years / 1e6 < age_myr:
        edges.add(planet.host.main_sequence_years / 1e6)  # the progenitor's light ends here
    dated = sorted([(i.time_myr, False, i) for i in impacts] + [(i.time_myr, True, i) for i in giant_impacts],
                   key=lambda item: item[0])
    cursor = 0
    previous = 0.0

    def advance(edge: float) -> None:
        """Advance elapsed processes, or settle an instantaneous change without spending time."""
        nonlocal previous
        run.follow(spin_track, edge)
        # Around a white dwarf the light's colour changes with the host (energy_balance weights by it).
        here = run.planet if run.planet.host is None else replace(
            run.planet, star_temperature_k=star_temperature_at(run.planet, edge * 1e6))
        years = (edge - previous) * 1e6
        flux = flux_w_m2(here, edge * 1e6)
        _steam(run, previous, edge, escaping)
        if years > 0:
            run.ledger, balance, threshold = _carbon_step(run.ledger, here, flux, run.liquid_since is not None,
                                                          years, escaping=escaping)
            if threshold and not any(e.kind == "limit_cycle" for e in run.events):
                run.events.append(VolatileEvent(edge, "limit_cycle", "CO2 builds until the ice melts, then weathering "
                                                "draws it down and the planet refreezes (carbonate–silicate limit cycle)"))
        else:
            if escaping:
                for species, reservoirs in run.ledger.items():
                    if reservoirs.atmosphere > 0:
                        run.ledger[species] = replace(reservoirs, atmosphere=0.0,
                                                      space=reservoirs.space + reservoirs.atmosphere)
            seed = run.balance.temperatures_k if run.balance else COLD_START_K
            balance = climate_now(here, run.ledger, flux, seed)
        run.ledger, balance = _equilibrate_co2(run.ledger, here, flux, balance)
        water_cover = here.cover(run.ledger["H2O"].surface)
        _trap_water(run, balance, edge)
        if here.cover(run.ledger["H2O"].surface) != water_cover:
            balance = climate_now(here, run.ledger, flux, balance.temperatures_k)
            run.ledger, balance = _equilibrate_co2(run.ledger, here, flux, balance)
        liquid = _liquid_fraction(balance, here, run.ledger) > LIQUID_TRACE
        molten = balance.mean_k >= ROCK_SOLIDUS_K
        wet_gyr = here.liquid_water_gyr + years / 1e9 if liquid else here.liquid_water_gyr
        crust_changed = molten != here.molten or (
            not molten and min(wet_gyr, REWORKING_GYR) != min(here.liquid_water_gyr, REWORKING_GYR))
        run.planet = replace(run.planet, molten=molten, liquid_water_gyr=wet_gyr)
        oxygen = run.ledger["O2"].atmosphere
        if years > 0:
            if liquid:
                since = run.liquid_since if run.liquid_since is not None else edge
                _maybe_oxygenate(run, oxygenic_life, edge, since)
            _oxygen(run, years, escaping, liquid)
        if crust_changed or run.ledger["O2"].atmosphere != oxygen:
            # Refresh derived climate from the committed crust and air. Do not run elapsed processes again.
            here = replace(here, molten=molten, liquid_water_gyr=wet_gyr)
            balance = climate_now(here, run.ledger, flux, balance.temperatures_k)
            run.ledger, balance = _equilibrate_co2(run.ledger, here, flux, balance)
            liquid = _liquid_fraction(balance, here, run.ledger) > LIQUID_TRACE
        _track_liquid(run, liquid, edge)
        run.balance = balance
        previous = edge

    def checkpoint(time_myr: float) -> None:
        nonlocal cursor
        if previous < time_myr:
            advance(time_myr)
        changed = False
        while cursor < len(dated) and dated[cursor][0] <= time_myr:
            arrival, giant, impact = dated[cursor]
            cursor += 1
            if giant and spin_track is not None:
                run.spin = spin_track.kick(run.spin, impact)
                run.follow(None, time_myr)
                changed = True
            surface_k = run.balance.mean_k if run.balance else 288.0
            ledger, lost = _impact(run.ledger, run.planet, impact, giant, surface_k)
            changed |= ledger != run.ledger
            run.ledger = ledger
            if lost >= 0.1:
                kind = "giant_impact" if giant else "impact_erosion"
                run.events.append(VolatileEvent(arrival, kind, f"an impact blew off {lost:.0%} of the air"))
        if changed or run.balance is None:
            advance(time_myr)

    for edge in sorted(edges):
        # Giant impacts already make exact checkpoints. Resolve the largest ordinary impact in
        # each gap at its own time; accrue smaller ones at the first checkpoint after arrival.
        # This bounds extra climate solves when the bombardment sampler supplies hundreds of hits.
        largest_mass, arrival = 0.0, edge
        for i in range(cursor, len(dated)):
            time_myr, giant, impact = dated[i]
            if time_myr >= edge:
                break
            if not giant and impact.impactor_mass_kg > largest_mass:
                largest_mass, arrival = impact.impactor_mass_kg, time_myr
        if arrival < edge:
            checkpoint(arrival)
        checkpoint(edge)
    final = run.balance
    assert final is not None  # at least one interval always runs
    record = Volatiles(co2=run.ledger["CO2"], n2=run.ledger["N2"], o2=run.ledger["O2"], h2o=run.ledger["H2O"],
                       events=tuple(sorted(run.events, key=lambda event: event.time_myr)), retains_atmosphere=retains_atmosphere,
                       liquid_since_myr=run.liquid_since, liquid_water_gyr=run.planet.liquid_water_gyr,
                       climate_basis=final.basis)
    atmosphere = _air(run.ledger, run.planet, final.mean_k)
    composition = replace(planet.composition, water_coverage=planet.cover(record.h2o.surface))
    climate = climate_from_balance(final, atmosphere, composition, axial_tilt_deg=run.spin.axial_tilt_deg)
    return PlanetSnapshot(age_myr, record, atmosphere, composition, climate, run.spin, final,
                          run.life and climate.ocean_fraction > LIQUID_TRACE)


def _steam(run: _Run, start_myr: float, end_myr: float, escaping: bool) -> None:
    """Inside the runaway limit the oceans are steam and lose hydrogen to the star's XUV (Luger & Barnes
    2015). When the star drops below the limit the steam rains out, and the new oceans and fresh crust bury
    the air's CO2 as seafloor carbonate, as on the early Earth (Sleep & Zahnle 2001, JGR 106:1373). Outside
    the limit, oceans also boil where the whole surface is above water's boiling point, and rain out again
    when part of it cools below."""
    from .climate import water_boiling_point_k
    water = run.ledger["H2O"]
    planet = run.planet
    runaway = in_runaway(planet, end_myr * 1e6)
    if not runaway and run.runaway_steam:
        run.runaway_steam = False
        if water.atmosphere > 0:
            run.ledger["H2O"] = replace(water, surface=water.surface + water.atmosphere, atmosphere=0.0)
            co2 = run.ledger["CO2"]
            run.ledger["CO2"] = replace(co2, atmosphere=0.0, crust=co2.crust + co2.atmosphere)
            run.events.append(VolatileEvent(end_myr, "oceans_condensed", "the runaway ended: the steam rained "
                                            "into oceans, which buried the air's CO2 as carbonate"))
        return
    if not runaway:
        boil = water_boiling_point_k(sum(partial_pressures_bar(run.ledger, planet).values()))
        coldest = min(run.balance.temperatures_k) if run.balance is not None else 0.0
        too_hot = coldest >= boil if boil is not None else coldest > eb.WATER_FREEZE_K  # thin air: ice sublimes
        if not too_hot:
            if water.atmosphere > 0:
                run.ledger["H2O"] = replace(water, surface=water.surface + water.atmosphere, atmosphere=0.0)
            return
    else:
        run.runaway_steam = True
    if water.surface + water.cold_trap > 0:
        water = replace(water, atmosphere=water.atmosphere + water.surface + water.cold_trap,
                        surface=0.0, cold_trap=0.0)
        kind, text = (("runaway", "a runaway greenhouse turned the oceans to steam") if runaway else
                      ("boiled", "the greenhouse heated the whole surface past boiling and the oceans became steam"))
        if not any(e.kind == kind for e in run.events):
            run.events.append(VolatileEvent(end_myr, kind, text))
    if water.atmosphere <= 0:
        run.ledger["H2O"] = water
        return
    if escaping:
        run.ledger["H2O"] = replace(water, atmosphere=0.0, space=water.space + water.atmosphere)
        return
    if start_myr == end_myr:
        run.ledger["H2O"] = water
        return
    steam, oxygen = water.atmosphere, 0.0
    first = max(start_myr, end_myr * 1e-3)
    times = [first * (end_myr / first) ** (i / ESCAPE_SUBSTEPS) for i in range(ESCAPE_SUBSTEPS + 1)]
    for t0, t1 in zip(times, times[1:]):
        if steam <= 0:
            break
        lost, retained = _photolysis_kg(planet, steam, run.ledger["O2"].atmosphere + oxygen,
                                        math.sqrt(t0 * t1) * 1e6, (t1 - t0) * 1e6)
        steam -= lost
        oxygen += retained
    consumed = water.atmosphere - steam
    run.ledger["H2O"] = replace(water, atmosphere=steam, consumed=water.consumed + consumed)
    o2 = run.ledger["O2"]
    run.ledger["O2"] = replace(o2, atmosphere=o2.atmosphere + oxygen, produced=o2.produced + oxygen)
    if steam <= 0 and not any(e.kind == "desiccated" for e in run.events):
        run.events.append(VolatileEvent(end_myr, "desiccated", "the star's XUV split the last of the water; "
                                        "hydrogen escaped and oxygen stayed behind"))


def _photolysis_kg(planet: Planet, steam_kg: float, o2_kg: float, time_years: float, years: float,
                   ) -> tuple[float, float]:
    """Water destroyed and O2 left behind over ``years`` (Luger & Barnes 2015 eqs. 2–13, A6–A9).

    Hydrogen escapes at the energy-limited rate, minus what it spends dragging oxygen (η), or at the
    diffusion limit through the oxygen already present, whichever is smaller; at the diffusion limit no
    oxygen escapes. Each kilogram of hydrogen lost destroys nine of water."""
    f_xuv = xuv_fraction_at(planet, time_years) * flux_w_m2(planet, time_years)
    radius = planet.radius_km * 1000
    g = planet.gravity
    reference = XUV_EFFICIENCY * f_xuv * radius / (4 * G * planet.mass_kg * HYDROGEN_KG)  # H atoms m⁻² s⁻¹
    x = K_BOLTZMANN * ESCAPE_FLOW_K * reference / (10 * DIFFUSION_B * g * HYDROGEN_KG)
    eta = 0.0 if x < 1 else (x - 1) / (x + 8)
    energy_limited = reference / (1 + 8 * eta)
    h2o_moles, o2_moles = steam_kg / MOLAR_KG["H2O"], o2_kg / MOLAR_KG["O2"]
    o_over_h = (h2o_moles + 2 * o2_moles) / (2 * h2o_moles)
    diffusion = DIFFUSION_B * g * 15 * HYDROGEN_KG / (K_BOLTZMANN * ESCAPE_FLOW_K * (1 + o_over_h))
    if diffusion < energy_limited:
        flux, eta = diffusion, 0.0
    else:
        flux = energy_limited
    hydrogen_kg = 4 * math.pi * radius**2 * HYDROGEN_KG * flux * years * 3.15576e7
    lost = min(steam_kg, 9 * hydrogen_kg)
    return lost, lost * 8 / 9 * (1 - eta)


def _track_liquid(run: _Run, liquid: bool, time_myr: float) -> None:
    """Note when surface water freezes over or thaws."""
    if liquid and run.liquid_since is None:
        run.liquid_since = time_myr
        if any(e.kind == "froze" for e in run.events):
            run.events.append(VolatileEvent(time_myr, "thawed", "surface water thawed"))
    elif not liquid and run.liquid_since is not None:
        run.liquid_since = None
        run.events.append(VolatileEvent(time_myr, "froze", "the surface water froze over"))


def _maybe_oxygenate(run: _Run, oxygenic_life: tuple[bool, float], time_myr: float, liquid_since: float) -> None:
    """The biosphere layer: oxygenic life appears once surface water has been liquid long enough."""
    arises, delay_gyr = oxygenic_life
    if not arises or run.life:
        return
    if (time_myr - liquid_since) / 1e3 < delay_gyr:
        return
    run.life = True
    run.events.append(VolatileEvent(time_myr, "oxygenated", "photosynthesis filled the air with oxygen"))


def _oxygen(run: _Run, years: float, escaping: bool, liquid: bool) -> None:
    """O2 in the air: lost with everything else beyond the cosmic shoreline; otherwise oxidising the surface at
    Earth's sink rate scaled by outgassing; held at Earth's column while photosynthesis runs."""
    o2 = run.ledger["O2"]
    if escaping:
        run.ledger["O2"] = replace(o2, atmosphere=0.0, space=o2.space + o2.atmosphere)
        return
    co2 = run.ledger["CO2"]
    stock = (co2.interior + co2.crust) / ((EARTH_MANTLE_CO2 + EARTH_SURFACE_CO2) * M_EARTH)
    sunk = min(o2.atmosphere, EARTH_O2_SINK_KG_YR * stock * years)
    o2 = replace(o2, atmosphere=o2.atmosphere - sunk, crust=o2.crust + sunk)
    if run.life and liquid:
        target = EARTH_O2_COLUMN_KG_M2 * run.planet.area_m2
        made = max(0.0, target - o2.atmosphere)
        o2 = replace(o2, atmosphere=o2.atmosphere + made, produced=o2.produced + made)
    run.ledger["O2"] = o2
