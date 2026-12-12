"""Clear-sky radiative transfer for N2–CO2–H2O atmospheres, from HEXTOR's lookup tables.

Outgoing longwave radiation (OLR) and top-of-atmosphere albedo come from radiative transfer runs tabulated
by HEXTOR (Haqq-Misra & Hayworth 2022, doi:10.3847/PSJ/ac49eb; MIT licence; tables converted by
tools/convert_hextor_tables.py). Two tables are carried:

* ``n2-co2-3000k-rh0.8``: a 3000 K blackbody host; dry surface pressure 0.05–20 bar, CO2 mixing ratio
  1e-6–0.5, surface temperature 180–620 K, tropospheric relative humidity 0.8.
* ``n2-co2-sun-1bar``: the Sun; 1 bar of N2 plus 1e-4–10 bar of CO2, 190–370 K, saturated troposphere
  (the legacy v1 table).

Both hold a 200 K (or colder) isothermal stratosphere and no clouds. Thermal emission does not depend on
the host, so OLR always comes from the modern pressure-resolved 3000 K table (the legacy Sun table lacks
the water-vapour OLR plateau: 341 W/m² at 320 K against 294). Albedo does depend on the host's spectrum:
M dwarfs use the 3000 K table, 5300 K and hotter hosts the Sun's, and K dwarfs blend both linearly in
effective temperature.

Air thicker than a table's slice is added on, not extrapolated:

* Below the 3000 K table's 20 bar top, the deeper air is a convective layer on an adiabat. The analytic
  radiative–convective model of Robinson & Catling (2012, ApJ 757:104, doi:10.1088/0004-637X/757/1/104,
  eqs. 6, 9–11 and 27–28) puts the emission level at a fixed pressure for a fixed composition, so a planet
  with surface pressure p and temperature T radiates as the 20 bar column whose surface sits at the
  adiabat's 20 bar temperature, T·(20/p)^β, β = α(γ − 1)/γ, with α = 0.8 (their Venus fit, §4.1) and
  γ = 1 + 2/N from the gas's degrees of freedom (N = 5 for N2 and O2, 7 for CO2; their §2.3, eq. 9),
  mixed by mole fraction.
* The extra column scatters starlight: Rayleigh cross sections measured at 532.2 nm (Sneep & Ubachs 2005,
  JQSRT 92:293, doi:10.1016/j.jqsrt.2004.07.025, Table 2 and §6) scaled as λ⁻⁴, as a conservatively
  scattering Eddington layer (Meador & Weaver 1980, J. Atmos. Sci. 37:630,
  doi:10.1175/1520-0469(1980)037<0630:TSATRT>2.0.CO;2, Table 1, ω = 1, g = 0) over the table's own column,
  integrated over the host's blackbody spectrum. The Sun table holds 1 bar of N2, so around FGK hosts
  every bar of air above that is added the same way.

``column`` returns None only below the tables' 0.05 bar floor; callers then use the grey model. The fixed
80% humidity, steam and dry Venus-like air are the known weak spots (GENERATION.md §4.12.9).
"""

from __future__ import annotations

import bisect
import gzip
import json
import math
import struct
from array import array
from dataclasses import dataclass
from functools import cache
from pathlib import Path

TABLE_DIR = Path(__file__).with_name("radiation_tables")
TABLE_FILES = ("n2-co2-3000k-rh0.8.bin.gz", "n2-co2-sun-1bar.bin.gz")
M_DWARF_TABLE_MAX_K = 3900.0  # hosts at or below this use the 3000 K table alone
SUN_TABLE_MIN_K = 5300.0  # hosts at or above this use the Sun table alone
TABLE_TOP_BAR = 20.0  # deepest dry pressure in the 3000 K table
# The Sun table is computed for exactly 1 bar of N2; less N2 than this is too little to subtract the table's
# scattering from, so it is evaluated as is and labelled clamped (a tolerance choice). More is added on.
SUN_TABLE_N2_FLOOR_BAR = 0.75
SUN_TABLE_VALID_FCO2 = 0.4  # the legacy Sun table is set everywhere below this CO2 fraction
# Adiabat below a table's column (Robinson & Catling 2012): lapse rate as a fraction of the dry adiabat
# (their Venus fit, §4.1) and degrees of freedom per molecule (§2.3).
LAPSE_FRACTION = 0.8
DEGREES_OF_FREEDOM = {"N2": 5.0, "O2": 5.0, "CO2": 7.0}
# Rayleigh scattering cross sections at 532.2 nm, m² per molecule (Sneep & Ubachs 2005: N2 and CO2 measured,
# Table 2; O2 from their three-component fit, §6), scaled as λ⁻⁴ to other wavelengths.
RAYLEIGH_532_M2 = {"N2": 5.10e-31, "O2": 4.50e-31, "CO2": 12.4e-31}
MOLAR_MASS_KG = {"N2": 0.028014, "O2": 0.031998, "CO2": 0.04401}
AVOGADRO = 6.02214076e23
# Host spectrum for the scattering integral: blackbody in log-spaced bands over 0.2–5 µm.
SPECTRUM_BANDS = 32
SPECTRUM_UM = (0.2, 5.0)
SURFACE_NODES = 21  # albedo of the column below, 0–1, for the adding step


@dataclass(frozen=True, slots=True)
class _Table:
    name: str
    star_temperature_k: float
    pressure: tuple[float, ...] | None  # None: fixed 1 bar N2 background (v1)
    fco2: tuple[float, ...]
    temperature: tuple[float, ...]
    zenith: tuple[float, ...]
    surfalb: tuple[float, ...]
    olr: array  # W/m², (pressure,) fco2, temperature
    palb: array  # (pressure,) fco2, temperature, zenith, surfalb


@cache
def _load(name: str) -> _Table:
    with gzip.open(TABLE_DIR / name, "rb") as handle:
        raw = handle.read()
    (length,) = struct.unpack_from("<I", raw)
    header = json.loads(raw[4:4 + length])
    offset, arrays = 4 + length, {}
    for spec in header["arrays"]:
        count = math.prod(spec["shape"])
        if spec.get("dtype", "f4") == "u2":  # scaled integers; `unset` marks cells the table leaves empty
            raw_values = array("H")
            raw_values.frombytes(raw[offset:offset + 2 * count])
            scale, unset = spec["scale"], spec["unset"]
            values = array("f", [math.nan if v == unset else v * scale for v in raw_values])
            offset += 2 * count
        else:
            values = array("f")
            values.frombytes(raw[offset:offset + 4 * count])
            offset += 4 * count
        arrays[spec["name"]] = values
    axes = header["axes"]
    return _Table(name=name, star_temperature_k=header["star_temperature_k"],
                  pressure=tuple(axes["pressure"]) if "pressure" in axes else None,
                  fco2=tuple(axes["fco2"]), temperature=tuple(axes["temperature"]),
                  zenith=tuple(axes["zenith"]), surfalb=tuple(axes["surfalb"]),
                  olr=arrays["olr"], palb=arrays["palb"])


def _bracket(axis: tuple[float, ...], value: float, log: bool = False) -> tuple[int, float]:
    """Lower index and weight of the upper node; clamps outside the axis."""
    if value <= axis[0]:
        return 0, 0.0
    if value >= axis[-1]:
        return len(axis) - 2, 1.0
    i = bisect.bisect_right(axis, value) - 1
    a, b = axis[i], axis[i + 1]
    if log:
        return i, (math.log(value) - math.log(a)) / (math.log(b) - math.log(a))
    return i, (value - a) / (b - a)


class _Slice:
    """One table reduced to a fixed composition: OLR(T) and albedo(T, zenith, surface albedo)."""

    def __init__(self, table: _Table, dry_pressure_bar: float, co2_fraction: float):
        nt, nz, ns = len(table.temperature), len(table.zenith), len(table.surfalb)
        ci, cw = _bracket(table.fco2, max(co2_fraction, 1e-12), log=True)
        if table.pressure is None:
            corners = [(ci, 1 - cw), (ci + 1, cw)]
        else:
            pi, pw = _bracket(table.pressure, dry_pressure_bar, log=True)
            nc = len(table.fco2)
            corners = [(pi * nc + ci, (1 - pw) * (1 - cw)), (pi * nc + ci + 1, (1 - pw) * cw),
                       ((pi + 1) * nc + ci, pw * (1 - cw)), ((pi + 1) * nc + ci + 1, pw * cw)]
        self._corners = [(row, w) for row, w in corners if w > 0]
        self._table = table
        self.temperature = table.temperature
        self.zenith = table.zenith
        self.surfalb = table.surfalb
        self._nz, self._ns = nz, ns
        self._block = nt * nz * ns
        self._palb: dict[int, float] = {}  # albedo nodes, filled on demand
        self._curves: dict[tuple[int, float], tuple[tuple[float, ...], tuple[float, float, float] | None]] = {}
        self.olr = [sum(w * table.olr[row * nt + k] for row, w in self._corners) for k in range(nt)]
        # Unset cells exist only in the legacy table's CO2-condensing corner; refuse the whole slice.
        self.valid = not any(math.isnan(v) for v in self.olr) and not (
            table.pressure is None and any(math.isnan(table.palb[row * self._block + k])
                                           for row, _ in self._corners for k in range(self._block)))
        # Effective power-law exponents at both temperature ends, as HEXTOR extrapolates OLR.
        t, o = self.temperature, self.olr
        self._n_low = math.log(o[1] / o[0]) / math.log(t[1] / t[0]) if self.valid else 4.0
        self._n_high = math.log(o[-1] / o[-2]) / math.log(t[-1] / t[-2]) if self.valid else 4.0

    def _node(self, index: int) -> float:
        value = self._palb.get(index)
        if value is None:
            palb, block = self._table.palb, self._block
            value = self._palb[index] = sum(w * palb[row * block + index] for row, w in self._corners)
        return value

    def olr_w_m2(self, temperature_k: float) -> float:
        t = self.temperature
        if temperature_k < t[0]:
            return self.olr[0] * (temperature_k / t[0]) ** self._n_low
        if temperature_k > t[-1]:
            return self.olr[-1] * (temperature_k / t[-1]) ** self._n_high
        i, w = _bracket(t, temperature_k)
        return self.olr[i] * (1 - w) + self.olr[i + 1] * w

    def _curve(self, k: int, zenith_deg: float) -> tuple[tuple[float, ...], tuple[float, float, float] | None]:
        """Albedo over the surface-albedo axis at temperature node k and one zenith angle, plus the adding
        fit used below the axis (cached: each belt keeps one zenith)."""
        key = (k, zenith_deg)
        curve = self._curves.get(key)
        if curve is None:
            nz, ns = self._nz, self._ns
            zi, zw = _bracket(self.zenith, zenith_deg)
            values = tuple(self._node((k * nz + zi) * ns + s) * (1 - zw) + self._node((k * nz + zi + 1) * ns + s) * zw
                           for s in range(ns))
            fit = None
            if self.surfalb[0] > 0:
                # Below the axis (the Sun table starts at 0.2): an atmosphere over a Lambertian surface
                # reflects R + t·a/(1 − r·a) (adding method); fit it through the first three nodes.
                fit = _adding_fit(self.surfalb[0], self.surfalb[1], self.surfalb[2], *values[:3])
            curve = self._curves[key] = (values, fit)
        return curve

    def _on_curve(self, curve: tuple[tuple[float, ...], tuple[float, float, float] | None], surface: float) -> float:
        values, fit = curve
        axis = self.surfalb
        if surface >= axis[0] or fit is None:
            si, sw = _bracket(axis, surface)
            return values[si] * (1 - sw) + values[si + 1] * sw
        r, t, offset = fit
        return offset + t * surface / (1 - r * surface)

    def albedo(self, temperature_k: float, zenith_deg: float, surface_albedo: float) -> float:
        ti, tw = _bracket(self.temperature, temperature_k)
        low = self._on_curve(self._curve(ti, zenith_deg), surface_albedo)
        high = self._on_curve(self._curve(ti + 1, zenith_deg), surface_albedo)
        return min(1.0, max(0.0, low * (1 - tw) + high * tw))


def _adding_fit(a1: float, a2: float, a3: float, p1: float, p2: float, p3: float) -> tuple[float, float, float]:
    """(r, t, offset) with P(a) = offset + t·a/(1 − r·a) through three points, r by bisection on the
    ratio of the secant slopes."""
    low, high = -0.99 / a3, 0.99 / a3
    r = t = 0.0
    for _ in range(60):
        r = (low + high) / 2
        g1, g2, g3 = a1 / (1 - r * a1), a2 / (1 - r * a2), a3 / (1 - r * a3)
        t = (p2 - p1) / (g2 - g1)
        if p1 + t * (g3 - g1) - p3 > 0:
            high = r
        else:
            low = r
    return r, t, p1 - t * a1 / (1 - r * a1)


class _Scatterer:
    """A conservatively scattering Rayleigh layer (Eddington, ω = 1, g = 0: Meador & Weaver 1980 Table 1)
    added over a column whose own albedo acts as the Lambertian floor, integrated over the host's blackbody.
    Per zenith angle the result is tabulated over the floor's albedo and interpolated."""

    def __init__(self, optical_depth_532: float, star_temperature_k: float):
        low, high = SPECTRUM_UM
        self._bands = []
        total = 0.0
        for i in range(SPECTRUM_BANDS):
            a = low * (high / low) ** (i / SPECTRUM_BANDS)
            b = low * (high / low) ** ((i + 1) / SPECTRUM_BANDS)
            lam = math.sqrt(a * b)
            weight = (b - a) / lam**5 / math.expm1(14387.77 / (lam * star_temperature_k))  # Planck, λ in µm
            self._bands.append((optical_depth_532 * (0.5322 / lam) ** 4, weight))
            total += weight
        self._bands = [(tau, w / total) for tau, w in self._bands]
        self._tables: dict[float, tuple[float, ...]] = {}

    @staticmethod
    def _reflect(tau: float, mu: float) -> float:
        return (tau + (2 / 3 - mu) * -math.expm1(-tau / mu)) / (4 / 3 + tau)

    def _table(self, zenith_deg: float) -> tuple[float, ...]:
        table = self._tables.get(zenith_deg)
        if table is None:
            mu = max(math.cos(math.radians(zenith_deg)), 0.05)
            nodes = [0.0] * SURFACE_NODES
            for tau, w in self._bands:
                direct, diffuse = self._reflect(tau, mu), self._reflect(tau, 2 / 3)
                for j in range(SURFACE_NODES):
                    floor = j / (SURFACE_NODES - 1)
                    nodes[j] += w * (direct + (1 - direct) * (1 - diffuse) * floor / (1 - diffuse * floor))
            table = self._tables[zenith_deg] = tuple(nodes)
        return table

    def over(self, floor_albedo: float, zenith_deg: float) -> float:
        table = self._table(zenith_deg)
        x = min(max(floor_albedo, 0.0), 1.0) * (SURFACE_NODES - 1)
        j = min(int(x), SURFACE_NODES - 2)
        return table[j] + (table[j + 1] - table[j]) * (x - j)


@dataclass(frozen=True, slots=True)
class Column:
    """A composition's clear-sky radiation for one host star: OLR(T) and albedo(T, zenith, surface).

    ``adiabat`` is T(table top)/T(surface) when the air runs deeper than the thermal slice (1 inside it);
    each reflecting slice may carry the Rayleigh layer of the air it does not hold; ``deck_albedo``, when
    set, is a cloud deck's albedo that replaces the clear-sky one."""

    thermal: _Slice
    reflection: tuple[tuple[_Slice, float, _Scatterer | None], ...]
    basis: str
    temperature_range_k: tuple[float, float]  # surface temperatures the OLR nodes cover
    adiabat: float = 1.0
    deck_albedo: float | None = None

    def olr_w_m2(self, temperature_k: float) -> float:
        return self.thermal.olr_w_m2(temperature_k * self.adiabat)

    def albedo(self, temperature_k: float, zenith_deg: float, surface_albedo: float) -> float:
        if self.deck_albedo is not None:
            return self.deck_albedo
        level = temperature_k * self.adiabat
        total = 0.0
        for piece, weight, scatterer in self.reflection:
            below = piece.albedo(level, zenith_deg, surface_albedo)
            total += weight * (below if scatterer is None else scatterer.over(below, zenith_deg))
        return total


def sun_weight(star_temperature_k: float) -> float:
    """Share of the Sun table in the albedo: 0 for M dwarfs, 1 from 5300 K up."""
    return min(1.0, max(0.0, (star_temperature_k - M_DWARF_TABLE_MAX_K) / (SUN_TABLE_MIN_K - M_DWARF_TABLE_MAX_K)))


def _scatterer(extra_bar: float, gases_bar: dict[str, float], gravity_m_s2: float,
               star_temperature_k: float) -> _Scatterer | None:
    """Rayleigh layer of ``extra_bar`` of air with the given mix: column N = p/(g·m̄) molecules per m²."""
    if extra_bar <= 1e-3:
        return None
    dry = sum(gases_bar.values())
    shares = {gas: p / dry for gas, p in gases_bar.items()}
    molecule_kg = sum(x * MOLAR_MASS_KG[gas] for gas, x in shares.items()) / AVOGADRO
    molecules = extra_bar * 1e5 / (gravity_m_s2 * molecule_kg)
    return _Scatterer(molecules * sum(x * RAYLEIGH_532_M2[gas] for gas, x in shares.items()), star_temperature_k)


def column(star_temperature_k: float, *, n2_bar: float, o2_bar: float, co2_bar: float, gravity_m_s2: float,
           deck_albedo: float | None = None) -> Column | None:
    """Clear-sky radiation for N2 + O2 + CO2 (+ water vapor at the tables' humidity); O2 stands in for N2 in
    the tables. None below 0.05 bar of dry air (the grey model's). Air deeper than 20 bar follows the
    adiabat below the table's column ("+rc"), and air the reflecting slice does not hold scatters above it
    ("+rayleigh"). A composition beyond a table's axes is evaluated at the nearest edge and the basis says so
    ("-clamped"): CO2 above half the column (its strongest bands are already saturated there, so this
    understates the extra warming), and N2 below the Sun table's 1 bar (Rayleigh scattering overstated)."""
    m_table = _load(TABLE_FILES[0])
    pressures = m_table.pressure or ()
    diatomic = n2_bar + o2_bar
    dry = diatomic + co2_bar
    if dry < pressures[0]:
        return None
    fraction = co2_bar / dry
    clamped = fraction > m_table.fco2[-1]
    gases = {"N2": n2_bar, "O2": o2_bar, "CO2": co2_bar}
    top = min(dry, TABLE_TOP_BAR)
    thermal = _Slice(m_table, top, min(fraction, m_table.fco2[-1]))
    adiabat = 1.0
    if dry > top:
        freedom = sum(p / dry * DEGREES_OF_FREEDOM[gas] for gas, p in gases.items())
        gamma = 1 + 2 / freedom
        adiabat = (top / dry) ** (LAPSE_FRACTION * (gamma - 1) / gamma)
    weight = sun_weight(star_temperature_k)
    reflection: list[tuple[_Slice, float, _Scatterer | None]] = []
    if weight < 1:
        reflection.append((thermal, 1 - weight, _scatterer(dry - top, gases, gravity_m_s2, star_temperature_k)))
    if weight > 0:
        sun_table = _load(TABLE_FILES[1])
        clamped |= diatomic < SUN_TABLE_N2_FLOOR_BAR
        co2_used = min(co2_bar, sun_table.fco2[-1] / (1 - sun_table.fco2[-1]))
        clamped |= co2_used < co2_bar
        sun = _Slice(sun_table, 1.0 + co2_used, co2_used / (1.0 + co2_used))
        if not sun.valid:  # the legacy table leaves its cold CO2-condensing corner (fCO2 ≥ 0.41) unset
            co2_used = SUN_TABLE_VALID_FCO2 / (1 - SUN_TABLE_VALID_FCO2)
            sun, clamped = _Slice(sun_table, 1.0 + co2_used, SUN_TABLE_VALID_FCO2), True
        reflection.append((sun, weight, _scatterer(dry - (1.0 + co2_used), gases, gravity_m_s2, star_temperature_k)))
    basis = "hextor-3000k" if weight == 0 else "hextor-sun" if weight == 1 else "hextor-3000k+sun"
    basis += "-clamped" if clamped else ""
    basis += "+rc" if adiabat < 1 else ""
    basis += "+rayleigh" if any(s is not None for _, _, s in reflection) else ""
    basis += "+deck" if deck_albedo is not None else ""
    # The surface must lie within the table's temperatures; the colder 20 bar level of a deep column uses the
    # table's own power-law extrapolation below its first node, as HEXTOR does.
    return Column(thermal=thermal, reflection=tuple(reflection), basis=basis,
                  temperature_range_k=(thermal.temperature[0], thermal.temperature[-1] / adiabat),
                  adiabat=adiabat, deck_albedo=deck_albedo)
