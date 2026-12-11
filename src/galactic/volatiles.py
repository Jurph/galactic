"""Volatile inventories and their history: where a rocky planet's CO2, N2, O2 and water are, and why.

A planet starts with finite inventories, split between its interior and its surface, and the history
runner moves mass between reservoirs over coarse intervals and at dated impacts:

* outgassing returns interior and crustal carbon and nitrogen to the air;
* silicate weathering, which needs liquid water on exposed land, buries CO2 as carbonate;
* CO2 above its frost point at the coldest belt condenses into polar ice (Mars), and sublimes back;
* a planet beyond the cosmic shoreline loses whatever reaches its air;
* a runaway greenhouse boils the oceans away (hydrogen escapes, oxygen oxidises the crust);
* impacts erode the air and deliver their own volatiles, in time order, so the same impact early or late
  in a planet's life leaves a different present.

The climate at each interval comes from energy_balance, which in turn sets weathering, condensation and
whether water is liquid. The result is the present ledger plus a short record of the events that changed
it. Every reservoir is a mass in kg. Mass only moves between reservoirs, except: impacts add it (tallied
as ``delivered``), escape removes it (tallied as ``space``), a runaway splits water into escaped hydrogen
and crustal oxygen, and photosynthesis adds O2 whose buried organic carbon is not tracked.

Not modelled yet: seafloor weathering (ocean worlds without land never draw CO2 down), stagnant-lid
outgassing, declining interior heat (outgassing is a constant fraction of the stock per year), small
impactors' cumulative erosion, rocky and metallic impactors' volatiles, and water delivered by comets.

Anchors and sources:
* Earth's carbon, nitrogen and water: Marty (2012, EPSL 313:56, doi:10.1016/j.epsl.2011.10.040), Table 1
  (surface: air + oceans + sediments; bulk mantle). Air: NASA Earth fact sheet.
* Modern CO2 outgassing 7.5 Tmol/yr and the weathering law W ∝ (pCO2)^β e^{k_act ΔT} (1 + k_run ΔT)^0.65,
  β = 0.5, k_act = 0.09 K⁻¹, k_run = 0.045 K⁻¹: Haqq-Misra et al. (2016, ApJ 827:120, eq. 3).
* Impact erosion and impactor retention: Shuvalov (2009) fits as given by Wyatt, Kral & Sinclair (2020,
  MNRAS 491:782, eqs. 5–8); giant impacts: Schlichting, Sari & Yalinewich (2015, Icarus 247:81).
* Impactor volatiles: CI chondrite H, C, N (Lodders 2003, ApJ 591:1220, Table 3) for carbonaceous bodies;
  Wyatt et al. (2020 §3.5.1)'s 20% non-water volatile mass for comets.
* Solar-type brightening: Gough (1981, Sol. Phys. 74:21).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from . import energy_balance as eb
from . import procgen as pg
from . import radiation
from .atmospheres import RUNAWAY_GREENHOUSE, habitable_flux
from .bombardment import VARIETY_DENSITY, Impact
from .model import Atmosphere, Reservoirs, VolatileEvent, Volatiles
from .procgen import SeededRandom

G = 6.674e-11
M_EARTH = 5.972e24
R_EARTH_M = 6.371e6
EARTH_AREA_M2 = 4 * math.pi * R_EARTH_M**2
EARTH_IRRADIANCE_W_M2 = 1361.0
K_BOLTZMANN = 1.380649e-23
MOLAR_KG = {"CO2": 0.04401, "N2": 0.028014, "O2": 0.031998, "H2O": 0.018015}
SPECIES = ("CO2", "N2", "O2", "H2O")

# Earth inventories per kg of planet (Marty 2012 Table 1; mol → kg of the molecule).
EARTH_SURFACE_CO2 = 1.29e-3 * MOLAR_KG["CO2"]  # 1.29e-6 mol C per g of Earth → kg CO2 per kg
EARTH_MANTLE_CO2 = 2.55e23 * MOLAR_KG["CO2"] / M_EARTH  # bulk mantle C, 2.5 ± 1.0 × 10²³ mol
EARTH_SURFACE_N2 = 5.98e-5 * MOLAR_KG["N2"] / 2  # 5.98e-8 mol N per g; two N per N2
EARTH_MANTLE_N2 = 3.6e20 * MOLAR_KG["N2"] / 2 / M_EARTH  # silicate-Earth N, 3.6 ± 1.8 × 10²⁰ mol
EARTH_OCEAN_KG = 1.4e21  # NASA hydrosphere
EARTH_OCEAN_COVER = 0.71
EARTH_O2_COLUMN_KG_M2 = 0.2314 * 5.1e18 / EARTH_AREA_M2  # 23.1% of the air's 5.1e18 kg, by mass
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
SOLAR_LIKE_K = 5300.0  # Gough's brightening is a solar model: applied to hosts this hot and hotter
GOUGH_BETA, SUN_AGE_GYR = 0.4, 4.57


# Atmosphere classes for renderers and the finder, from the present gas mix.
NO_AIR_BAR = 1e-5  # below this the air is an exosphere (the Moon, Mercury)
THICK_CO2_BAR = 10.0


def atmosphere_from(volatiles: Volatiles, planet: Planet, surface_temperature_k: float) -> Atmosphere:
    """The Atmosphere record: total pressure, gas mix, mean molecular mass and scale height."""
    ledger = {s: volatiles.species(s) for s in SPECIES}
    pressures = partial_pressures_bar(ledger, planet)
    total = sum(pressures.values())
    if total < NO_AIR_BAR:
        return Atmosphere("NONE", 0.0, 0.0, 0.0, 0.0)
    share = {s: p / total for s, p in pressures.items()}
    if share["CO2"] >= 0.5:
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
    """Partial pressures of the dry gases: column weight g·M/A shared by mole fraction."""
    masses = {s: ledger[s].atmosphere for s in ("CO2", "N2", "O2")}
    total_kg = sum(masses.values())
    if total_kg <= 0:
        return {s: 0.0 for s in masses}
    pressure = planet.gravity * total_kg / planet.area_m2 / 1e5
    moles = {s: m / MOLAR_KG[s] for s, m in masses.items()}
    n = sum(moles.values())
    return {s: pressure * moles[s] / n for s in masses}


def bar_to_kg(pressure_bar: float, species: str, planet: Planet, ledger: dict[str, Reservoirs]) -> float:
    """Atmospheric mass of a species at a partial pressure, holding the others' moles fixed."""
    others = {s: ledger[s].atmosphere / MOLAR_KG[s] for s in ("CO2", "N2", "O2") if s != species}
    other_mass = sum(ledger[s].atmosphere for s in ("CO2", "N2", "O2") if s != species)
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
    """Gough (1981) brightening for solar-type hosts, scaled from the present; others held constant."""
    if planet.star_temperature_k < SOLAR_LIKE_K:
        return planet.luminosity_solar

    def relative(t_gyr: float) -> float:
        return 1 / (1 + GOUGH_BETA * (1 - min(t_gyr, 2 * SUN_AGE_GYR) / SUN_AGE_GYR))

    return planet.luminosity_solar * relative(time_years / 1e9) / relative(planet.age_years / 1e9)


def flux_w_m2(planet: Planet, time_years: float) -> float:
    eccentric = 1 / math.sqrt(1 - min(planet.eccentricity, 0.99) ** 2)  # orbit-averaged flux
    return EARTH_IRRADIANCE_W_M2 * luminosity_at(planet, time_years) / planet.distance_au**2 * eccentric


# ---------------------------------------------------------------------------------------------------------
# Climate at one moment
# ---------------------------------------------------------------------------------------------------------
GREY_ABSORBER_PER_BAR = {"CO2": 1.5, "N2": 0.2, "O2": 0.2}  # climate.ABSORBER_PER_BAR, per gas
THICK_CO2_DECK_BAR = 10.0  # CO2-dominated air this thick holds a Venus-like acid cloud deck
VENUS_DECK_ALBEDO = 0.75  # generate.CLOUD_DECK_ALBEDO["CO2_THICK"]


def climate_now(planet: Planet, ledger: dict[str, Reservoirs], flux: float, start: tuple[float, ...] | float,
                ) -> eb.Balance:
    pressures = partial_pressures_bar(ledger, planet)
    total = sum(pressures.values())
    cover = planet.cover(ledger["H2O"].surface)
    from .climate import WATER_TRIPLE_POINT_BAR
    liquid_possible = total >= WATER_TRIPLE_POINT_BAR
    ground = eb.Ground(ocean_fraction=cover if liquid_possible else 0.0, water=cover > 0.001)
    geometry = eb.geometry(locked=planet.locked, axial_tilt_deg=planet.axial_tilt_deg)
    diffusion = eb.diffusion_w_m2_k(locked=planet.locked, pressure_bar=total, partial_bar=pressures)
    column = radiation.column(planet.star_temperature_k, n2_bar=pressures["N2"] + pressures["O2"],
                              co2_bar=pressures["CO2"])
    if column is not None:
        balance = eb.solve(column, flux_w_m2=flux, star_temperature_k=planet.star_temperature_k, ground=ground,
                           geometry_=geometry, diffusion=diffusion, start_k=start)
        low, high = column.temperature_range_k
        if low <= balance.mean_k <= high:
            return balance
    co2_dominated = total > 0 and pressures["CO2"] / total >= 0.5 and cover <= 0.001  # sulfur dissolves in oceans
    grey = eb.GreyRadiation(
        dry_optical_depth=sum(GREY_ABSORBER_PER_BAR[s] * p for s, p in pressures.items()),
        wet=min(1.0, cover / 0.5) if liquid_possible and cover > 0.02 else 0.0,
        cloud_deck_albedo=VENUS_DECK_ALBEDO if co2_dominated and total >= THICK_CO2_DECK_BAR else None)
    return eb.solve(grey, flux_w_m2=flux, star_temperature_k=planet.star_temperature_k, ground=ground,
                    geometry_=geometry, diffusion=diffusion, start_k=start)


def liquid_fraction(balance: eb.Balance, planet: Planet, ledger: dict[str, Reservoirs]) -> float:
    """Area of open liquid water: ocean cover on belts above freezing and below boiling."""
    from .climate import water_boiling_point_k
    pressures = partial_pressures_bar(ledger, planet)
    boil = water_boiling_point_k(sum(pressures.values()))
    if boil is None:
        return 0.0
    cover = planet.cover(ledger["H2O"].surface)
    weights = balance.geometry.weights
    total = sum(weights)
    return sum(w * cover * (1 - eb.ice_fraction(t)) for w, t in zip(weights, balance.temperatures_k)
               if t < boil) / total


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
        planet = Planet(M_EARTH, 6371.0, 5514.0, 5772.0, 1.0, 1.0, 0.0167, 23.44, False, 4.57e9, EARTH_OCEAN_COVER)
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
            if liquid_fraction(balance, planet, s) > LIQUID_TRACE:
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
    if pressure > saturation:
        keep = bar_to_kg(saturation, "CO2", planet, ledger)
        return {**ledger, "CO2": replace(co2, atmosphere=keep, surface=co2.surface + co2.atmosphere - keep)}
    if co2.surface > 0:
        room = bar_to_kg(saturation, "CO2", planet, ledger) - co2.atmosphere
        moved = min(co2.surface, max(0.0, room))
        return {**ledger, "CO2": replace(co2, atmosphere=co2.atmosphere + moved, surface=co2.surface - moved)}
    return ledger


def _impact(ledger: dict[str, Reservoirs], planet: Planet, impact: Impact, giant: bool, surface_k: float,
            ) -> tuple[dict[str, Reservoirs], float]:
    """Erode the air and deliver the impactor's volatiles; returns the ledger and the fraction of air lost."""
    air = sum(ledger[s].atmosphere for s in ("CO2", "N2", "O2"))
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
    for s in ("CO2", "N2", "O2"):
        r = out[s]
        gone = r.atmosphere * lost_fraction
        add = delivered.get(s, 0.0)
        out[s] = replace(r, atmosphere=r.atmosphere - gone + add, space=r.space + gone, delivered=r.delivered + add)
    if delivered.get("H2O"):
        w = out["H2O"]
        out["H2O"] = replace(w, surface=w.surface + delivered["H2O"], delivered=w.delivered + delivered["H2O"])
    return out, lost_fraction


def _mean_molecular_kg(ledger: dict[str, Reservoirs]) -> float:
    moles = sum(ledger[s].atmosphere / MOLAR_KG[s] for s in ("CO2", "N2", "O2"))
    mass = sum(ledger[s].atmosphere for s in ("CO2", "N2", "O2"))
    return (mass / moles) / 6.02214076e23 if moles > 0 else 0.029 / 6.02214076e23


# ---------------------------------------------------------------------------------------------------------
# The history
# ---------------------------------------------------------------------------------------------------------
@dataclass(slots=True)
class _Run:
    planet: Planet
    ledger: dict[str, Reservoirs]
    events: list[VolatileEvent] = field(default_factory=list)
    liquid_since: float | None = None
    liquid: bool = False
    profile: tuple[float, ...] | float = 288.0
    balance: eb.Balance | None = None


def initial_ledger(rng: SeededRandom, planet: Planet) -> dict[str, Reservoirs]:
    """Earth's carbon and nitrogen per unit mass, spread by an unmeasured factor. The surface share of each
    starts outside the mantle, as Earth's does today. Where oceans condense (water, and starlight below the
    runaway limit) the early degassed CO2 starts as seafloor carbonate: water and fresh crust bury it
    within 10–100 Myr of the magma ocean (Sleep & Zahnle 2001, JGR 106:1373), before this history's first
    interval ends. Elsewhere it stays in the air."""
    m = planet.mass_kg

    def spread() -> float:
        return math.exp(rng.uniform(-math.log(VOLATILE_SPREAD), math.log(VOLATILE_SPREAD)))

    carbon, nitrogen = spread(), spread()
    surface_co2 = EARTH_SURFACE_CO2 * m * carbon
    young_flux = flux_w_m2(planet, FIRST_STEP_MYR * 1e6) / EARTH_IRRADIANCE_W_M2
    wet = planet.water_cover > 0 and young_flux <= habitable_flux(planet.star_temperature_k, RUNAWAY_GREENHOUSE)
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
    oxygenic_life: tuple[bool, float] = (False, math.inf), abiotic_oxygen_bar: float | None = None,
) -> tuple[Volatiles, eb.Balance]:
    """Run a rocky planet from shortly after formation to its present age.

    ``oxygenic_life`` is (life arises, delay in Gyr from continuous surface liquid to an oxygenated air);
    ``abiotic_oxygen_bar`` is the O2 a young M dwarf leaves after boiling the oceans (Luger & Barnes 2015).
    """
    run = _Run(planet, dict(ledger or initial_ledger(rng, planet)))
    age_myr = planet.age_years / 1e6
    if abiotic_oxygen_bar is not None:
        water = run.ledger["H2O"]
        run.ledger["H2O"] = replace(water, surface=0.0, space=water.space + water.surface)
        o2 = bar_to_kg(abiotic_oxygen_bar, "O2", planet, run.ledger)
        run.ledger["O2"] = replace(run.ledger["O2"], atmosphere=o2)
        run.events.append(VolatileEvent(0.0, "abiotic_oxygen", "the young star boiled the oceans; oxygen left behind"))
    if not retains_atmosphere:
        run.events.append(VolatileEvent(0.0, "escape", "stellar XUV strips whatever reaches the air"))
    start = min(FIRST_STEP_MYR, age_myr)
    edges = [start * (age_myr / start) ** (i / STEPS) for i in range(STEPS + 1)] if age_myr > start else [age_myr]
    dated = sorted([(i.time_myr, False, i) for i in impacts] + [(i.time_myr, True, i) for i in giant_impacts],
                   key=lambda item: item[0])
    cursor = 0
    previous = 0.0
    for edge in edges:
        while cursor < len(dated) and dated[cursor][0] <= edge:
            time_myr, giant, impact = dated[cursor]
            cursor += 1
            surface_k = run.balance.mean_k if run.balance else 288.0
            run.ledger, lost = _impact(run.ledger, planet, impact, giant, surface_k)
            if lost >= 0.1:
                kind = "giant_impact" if giant else "impact_erosion"
                run.events.append(VolatileEvent(time_myr, kind, f"an impact blew off {lost:.0%} of the air"))
        years = (edge - previous) * 1e6
        flux = flux_w_m2(planet, edge * 1e6)
        _runaway(run, flux, edge)
        # Polar CO2 ice rejoins the air for the interval; _condense freezes out again what the cold allows.
        co2 = run.ledger["CO2"]
        run.ledger["CO2"] = replace(co2, atmosphere=co2.atmosphere + co2.surface, surface=0.0)
        run.ledger, balance, threshold = _carbon_step(run.ledger, planet, flux, run.liquid, years,
                                                      escaping=not retains_atmosphere)
        if threshold and not any(e.kind == "limit_cycle" for e in run.events):
            run.events.append(VolatileEvent(edge, "limit_cycle", "CO2 builds until the ice melts, then weathering "
                                            "draws it down and the planet refreezes (carbonate–silicate limit cycle)"))
        run.ledger = _condense(run.ledger, planet, balance)
        _track_liquid(run, balance, edge)
        _maybe_oxygenate(run, oxygenic_life, edge)
        run.balance, run.profile = balance, balance.temperatures_k
        previous = edge
    final = climate_now(planet, run.ledger, flux_w_m2(planet, planet.age_years), run.profile)
    return Volatiles(co2=run.ledger["CO2"], n2=run.ledger["N2"], o2=run.ledger["O2"], h2o=run.ledger["H2O"],
                     events=tuple(run.events), retains_atmosphere=retains_atmosphere,
                     liquid_since_myr=run.liquid_since, climate_basis=final.basis), final


def _runaway(run: _Run, flux: float, time_myr: float) -> None:
    """Kopparapu et al. (2013) runaway limit: oceans boil; hydrogen escapes and oxygen oxidises the crust."""
    water = run.ledger["H2O"]
    if water.surface <= 0:
        return
    if flux / EARTH_IRRADIANCE_W_M2 <= habitable_flux(run.planet.star_temperature_k, RUNAWAY_GREENHOUSE):
        return
    hydrogen = water.surface * 2.016 / 18.015
    oxygen = water.surface - hydrogen
    run.ledger["H2O"] = replace(water, surface=0.0, space=water.space + hydrogen)
    run.ledger["O2"] = replace(run.ledger["O2"], crust=run.ledger["O2"].crust + oxygen)
    if not any(e.kind == "runaway" for e in run.events):  # later impact-delivered water boils off unremarked
        run.events.append(VolatileEvent(time_myr, "runaway", "a runaway greenhouse boiled the oceans away"))


def _track_liquid(run: _Run, balance: eb.Balance, time_myr: float) -> None:
    """Note when surface water freezes over or thaws; oxygen from life fades into the crust once the
    oceans freeze (photosynthesis stops while weathering and volcanic gases keep consuming it)."""
    liquid = liquid_fraction(balance, run.planet, run.ledger) > LIQUID_TRACE
    if liquid and not run.liquid:
        run.liquid_since = time_myr
        if any(e.kind == "froze" for e in run.events):
            run.events.append(VolatileEvent(time_myr, "thawed", "surface water thawed"))
    elif run.liquid and not liquid:
        run.liquid_since = None
        run.events.append(VolatileEvent(time_myr, "froze", "the surface water froze over"))
        if any(e.kind == "oxygenated" for e in run.events) and run.ledger["O2"].atmosphere > 0:
            o2 = run.ledger["O2"]
            run.ledger["O2"] = replace(o2, atmosphere=0.0, crust=o2.crust + o2.atmosphere)
    run.liquid = liquid


def _maybe_oxygenate(run: _Run, oxygenic_life: tuple[bool, float], time_myr: float) -> None:
    arises, delay_gyr = oxygenic_life
    if not arises or run.liquid_since is None or run.ledger["O2"].atmosphere > 0:
        return
    if (time_myr - run.liquid_since) / 1e3 < delay_gyr:
        return
    o2 = EARTH_O2_COLUMN_KG_M2 * run.planet.area_m2
    run.ledger["O2"] = replace(run.ledger["O2"], atmosphere=o2)
    run.events.append(VolatileEvent(time_myr, "oxygenated", "photosynthesis filled the air with oxygen"))
