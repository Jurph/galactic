"""Surface reflectance: what each surface material reflects of its host star's light.

Climate needs a broadband (star-weighted) albedo; renderers need visible colour. Both come from the same
material spectrum, so materials live here, keyed by name, and every albedo the energy balance uses is
computed for the host star's spectrum. surface.cover_materials decides which materials a planet's land is
made of; the energy balance adds snow, sea ice and open ocean.

Sources:
* Snow and blue marine ice are the spectral end-members of Shields et al. (2013, Astrobiology 13:715,
  doi:10.1089/ast.2012.0961), whose Table 2 gives their broadband albedo under F, G, K and M host spectra
  with gases, clouds and Rayleigh scattering removed (the bare surface, which is what the radiation tables
  need). Sea ice lies between those end-members (snow-covered to bare); without a measured mix it takes
  their midpoint. Their two-band values (visible ≤ 0.7 µm / near-IR) are kept for colour.
* Open ocean: the Fresnel reflectance table HEXTOR uses (data/fresnel_reflct.dat), by zenith angle.
* Rock surfaces: Hu, Ehlmann & Seager (2012)'s eight surface types of rocky exoplanets (Table 2), mixed from
  USGS Spectral Library v7 mineral spectra (Kokaly et al. 2017, doi:10.5066/F7RR1WDJ, a U.S. Government
  data release with no stated restriction; spectra/usgs-splib07a.csv), plus metal, carbon, sulfur and
  water ice. ``broadband`` weights a spectrum by a blackbody host; ``colour`` gives its sRGB.
"""

from __future__ import annotations

import bisect
import math
from functools import cache
from pathlib import Path

# Shields et al. 2013 Table 2 hosts (F: HD 128167, G: Sun, K: HD 22049, M: AD Leo), coolest first.
SHIELDS_HOST_K = (3400.0, 5084.0, 5778.0, 6600.0)
SHIELDS_SNOW = (0.519, 0.748, 0.796, 0.834)
SHIELDS_BLUE_ICE = (0.0875, 0.224, 0.266, 0.318)
TWO_BAND = {  # (visible ≤ 0.7 µm, near-IR), Shields et al. 2013 §2.3 (CCSM3)
    "snow": (0.80, 0.68),
    "bare_ice": (0.67, 0.30),
}
# Fresnel reflectance of water (%) by incident angle 0–89°, HEXTOR data/fresnel_reflct.dat.
_FRESNEL_PERCENT = (
    2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1,
    2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1,
    2.1, 2.1, 2.1, 2.1, 2.1, 2.2, 2.2, 2.2, 2.2, 2.2,
    2.2, 2.3, 2.3, 2.3, 2.3, 2.4, 2.4, 2.4, 2.4, 2.5,
    2.5, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.1, 3.2, 3.4,
    3.5, 3.6, 3.8, 4.0, 4.2, 4.4, 4.7, 5.0, 5.4, 5.8,
    6.2, 6.6, 7.0, 7.5, 8.2, 9.6, 10.4, 11.4, 11.4, 12.4,
    13.6, 14.8, 16.2, 17.8, 19.6, 21.5, 23.8, 26.0, 28.8, 31.4,
    35.0, 38.6, 42.8, 47.6, 52.9, 58.6, 65.0, 72.0, 80.6, 89.6,
)


def _by_host(values: tuple[float, ...], star_temperature_k: float) -> float:
    hosts = SHIELDS_HOST_K
    t = min(hosts[-1], max(hosts[0], star_temperature_k))
    i = min(len(hosts) - 2, bisect.bisect_right(hosts, t) - 1)
    w = (t - hosts[i]) / (hosts[i + 1] - hosts[i])
    return values[i] * (1 - w) + values[i + 1] * w


def broadband(material: str, star_temperature_k: float, admix: tuple[tuple[str, float], ...] = ()) -> float:
    """Albedo of a material weighted by the host star's spectrum; ``admix`` mixes minor minerals into rock
    (``spectrum``)."""
    if material == "snow":
        return _by_host(SHIELDS_SNOW, star_temperature_k)
    if material == "blue_ice":
        return _by_host(SHIELDS_BLUE_ICE, star_temperature_k)
    if material == "sea_ice":
        return (_by_host(SHIELDS_SNOW, star_temperature_k) + _by_host(SHIELDS_BLUE_ICE, star_temperature_k)) / 2
    return star_weighted(spectrum(material, admix), star_temperature_k)


# ---------------------------------------------------------------------------------------------------------
# Mineral surfaces: measured spectra, mixed as Hu, Ehlmann & Seager (2012) mix them
# ---------------------------------------------------------------------------------------------------------
SPECTRA_FILE = Path(__file__).with_name("spectra") / "usgs-splib07a.csv"
# Hu, Ehlmann & Seager (2012, ApJ 752:7, doi:10.1088/0004-637X/752/1/7) Table 2: the eight surface types of
# rocky exoplanets and the minerals each mixes, by mixing ratio, from USGS Spectral Library v7 records
# (tools/convert_usgs_spectra.py names them). Where Hu used a measured rock or a mineral the library lacks,
# the stand-in is named:
# * basaltic: USGS fresh basalt BR93-46B stands in for Hu's basalt 79-3b (Wyatt et al. 2001).
# * feldspathic: USGS bytownite (a calcic plagioclase) + augite in Hu's 97:3 Fe-plagioclase:augite ratio,
#   standing in for Hu's measured lunar anorthosite 15415.
# * Fe-oxidized: Hu's nanophase hematite is the library's nanohematite BR93-34B2.
# * Hu's metal-rich (pyrite) surface, for crusts left after the mantle is stripped, has no selector here.
#   "metal" (an iron powder: bare core fragments) and "sulfur" (native sulfur, Io's volcanism) are outside
#   Hu's eight.
SURFACES = {
    "ultramafic": {"olivine": 0.60, "enstatite": 0.40},
    "feldspathic": {"bytownite": 0.97, "augite": 0.03},
    "basaltic": {"basalt": 1.0},
    "granitoid": {"microcline": 0.40, "quartz": 0.35, "albite": 0.20, "biotite": 0.05},
    "clay": {"saponite": 0.50, "serpentine": 0.50},
    "ice_rich": {"water_ice": 0.50, "basalt": 0.50},
    "water_ice": {"water_ice": 1.0},
    "fe_oxidized": {"hematite": 0.50, "basalt": 0.50},
    "metal": {"iron": 1.0},
    "sulfur": {"sulfur": 1.0},
}
# Rock types that take admixtures (surface.admixture: sulfur and carbon phases mixed through the crust).
ROCKS = frozenset({"ultramafic", "feldspathic", "basaltic", "granitoid", "clay", "fe_oxidized"})


@cache
def _library() -> tuple[tuple[float, ...], dict[str, tuple[float, ...]]]:
    lines = [line for line in SPECTRA_FILE.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
    names = lines[0].split(",")[1:]
    rows = [[float(v) for v in line.split(",")] for line in lines[1:]]
    grid = tuple(row[0] for row in rows)
    return grid, {name: tuple(row[i + 1] for row in rows) for i, name in enumerate(names)}


def _single_scattering(r: float) -> float:
    """Single-scattering albedo w from diffusive reflectance r0 = (1 − γ)/(1 + γ), γ = √(1 − w) (Hapke 1981,
    JGR 86:3039, doi:10.1029/JB086iB04p03039; isotropic scatterers)."""
    gamma = (1 - r) / (1 + r)
    return 1 - gamma * gamma


@cache
def spectrum(surface: str, admix: tuple[tuple[str, float], ...] = ()) -> tuple[float, ...]:
    """Reflectance of a surface type on the library grid (0.35–2.50 µm). Minerals mix intimately: their
    single-scattering albedos average by mixing ratio and convert back to reflectance, as Hu et al. (2012,
    §III) do after Mustard & Pieters (1989). ``admix`` (library mineral, mass fraction) pairs dilute a rock
    type's own minerals by the same rule; it applies only to ``ROCKS``. Weighting by mass assumes equal
    grain size and density: Hapke's cross-section weighting (∝ mass/(density × grain size)) would let fine
    opaques such as graphite darken more, but their grain sizes on planetary surfaces are unmeasured."""
    _, library = _library()
    parts = dict(SURFACES[surface])
    if admix and surface in ROCKS:
        added = sum(f for _, f in admix)
        parts = {name: share * (1 - added) for name, share in parts.items()}
        for name, fraction in admix:
            parts[name] = parts.get(name, 0.0) + fraction
    out = []
    for k in range(len(_library()[0])):
        w = sum(share * _single_scattering(min(library[name][k], 0.999)) for name, share in parts.items())
        gamma = math.sqrt(1 - w)
        out.append((1 - gamma) / (1 + gamma))
    return tuple(out)


def _planck(wavelength_um: float, temperature_k: float) -> float:
    return 1 / (wavelength_um**5 * math.expm1(14387.77 / (wavelength_um * temperature_k)))


@cache
def _star_bands(star_temperature_k: float) -> tuple[tuple[float, ...], float, float]:
    """Host blackbody weights on the library grid, and the shares of its light below and above it."""
    grid, _ = _library()
    step = grid[1] - grid[0]
    inside = [_planck(x, star_temperature_k) * step for x in grid]
    def integral(a: float, b: float, n: int = 400) -> float:
        h = math.log(b / a) / n
        return sum(_planck(x, star_temperature_k) * x * h for x in (a * math.exp((i + 0.5) * h) for i in range(n)))
    below = integral(0.05, grid[0] - step / 2)
    above = integral(grid[-1] + step / 2, 100.0)
    total = sum(inside) + below + above
    return tuple(v / total for v in inside), below / total, above / total


def star_weighted(reflectance: tuple[float, ...], star_temperature_k: float) -> float:
    """Broadband albedo under a blackbody host. Reflectance is held at the library's edge values outside
    0.35–2.50 µm (a stated assumption: no spectra there), which matters most around cool M dwarfs."""
    weights, below, above = _star_bands(star_temperature_k)
    return sum(w * r for w, r in zip(weights, reflectance)) + below * reflectance[0] + above * reflectance[-1]


# Colour: CIE 1931 2° observer from the multi-lobe Gaussian fit of Wyman, Sloan & Shirley (2013, JCGT 2(2):1–11,
# eq. 4 and Table 1), lit by an equal-energy illuminant, adapted to D65 by von Kries scaling in XYZ, then sRGB
# (IEC 61966-2-1: linear matrix and transfer function). The colour is intrinsic: renderers tint it by the
# host's light.
_CMF = (  # (α, β nm, γ, δ per nm) lobes for x̄, ȳ, z̄, as published
    ((0.362, 442.0, 0.0624, 0.0374), (1.056, 599.8, 0.0264, 0.0323), (-0.065, 501.1, 0.0490, 0.0382)),
    ((0.821, 568.8, 0.0213, 0.0247), (0.286, 530.9, 0.0613, 0.0322)),
    ((1.217, 437.0, 0.0845, 0.0278), (0.681, 459.0, 0.0385, 0.0725)),
)
_D65_WHITE = (0.95047, 1.0, 1.08883)
_SRGB = ((3.2406, -1.5372, -0.4986), (-0.9689, 1.8758, 0.0415), (0.0557, -0.2040, 1.0570))


def _cmf(axis: int, wavelength_nm: float) -> float:
    return sum(a * math.exp(-0.5 * ((wavelength_nm - b) * (g if wavelength_nm < b else d)) ** 2)
               for a, b, g, d in _CMF[axis])


def _encode(linear: float) -> float:
    linear = min(1.0, max(0.0, linear))
    return 12.92 * linear if linear <= 0.0031308 else 1.055 * linear ** (1 / 2.4) - 0.055


@cache
def colour(reflectance: tuple[float, ...]) -> tuple[float, float, float]:
    """sRGB (0–1, gamma-encoded) of a reflectance spectrum on the library grid."""
    grid, _ = _library()
    visible = [(x * 1000, v) for x, v in zip(grid, reflectance) if 0.36 <= x <= 0.83]
    xyz = [sum(_cmf(axis, nm) * v for nm, v in visible) for axis in range(3)]
    white = [sum(_cmf(axis, nm) for nm, _ in visible) for axis in range(3)]
    adapted = [xyz[i] / white[i] * _D65_WHITE[i] for i in range(3)]
    red, green, blue = (_encode(sum(m * c for m, c in zip(row, adapted))) for row in _SRGB)
    return red, green, blue


def surface_colour(surface: str, admix: tuple[tuple[str, float], ...] = ()) -> tuple[float, float, float]:
    return colour(spectrum(surface, admix))


def ocean(zenith_deg: float) -> float:
    """Open water by incidence angle (Fresnel), linear between whole degrees."""
    z = min(89.0, max(0.0, zenith_deg))
    i = min(88, int(math.floor(z)))
    w = z - i
    return (_FRESNEL_PERCENT[i] * (1 - w) + _FRESNEL_PERCENT[i + 1] * w) / 100.0
