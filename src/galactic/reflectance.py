"""Surface reflectance: what each surface material reflects of its host star's light.

Climate needs a broadband (star-weighted) albedo; renderers will need visible colour. Both come from the
same material spectrum, so materials live here, keyed by name, and every albedo the energy balance uses
is computed for the host star's spectrum. Geography will later assign materials to places; for now the
energy balance asks for bare land, snow, sea ice and open ocean.

Sources:
* Snow and blue marine ice are the spectral end-members of Shields et al. (2013, Astrobiology 13:715,
  doi:10.1089/ast.2012.0961), whose Table 2 gives their broadband albedo under F, G, K and M host spectra
  with gases, clouds and Rayleigh scattering removed (the bare surface, which is what the radiation tables
  need). Sea ice lies between those end-members (snow-covered to bare); without a measured mix it takes
  their midpoint. Their two-band values (visible ≤ 0.7 µm / near-IR) are kept for colour.
* Open ocean: the Fresnel reflectance table HEXTOR uses (data/fresnel_reflct.dat), by zenith angle.
* Bare land: a flat 0.30, Williams & Kasting (1997)'s ground albedo (HEXTOR's default), until geography
  supplies rock and soil spectra.
"""

from __future__ import annotations

import bisect
import math

# Shields et al. 2013 Table 2 hosts (F: HD 128167, G: Sun, K: HD 22049, M: AD Leo), coolest first.
SHIELDS_HOST_K = (3400.0, 5084.0, 5778.0, 6600.0)
SHIELDS_SNOW = (0.519, 0.748, 0.796, 0.834)
SHIELDS_BLUE_ICE = (0.0875, 0.224, 0.266, 0.318)
TWO_BAND = {  # (visible ≤ 0.7 µm, near-IR), Shields et al. 2013 §2.3 (CCSM3)
    "snow": (0.80, 0.68),
    "bare_ice": (0.67, 0.30),
}
FLAT = {"silicate": 0.30}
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


def broadband(material: str, star_temperature_k: float) -> float:
    """Albedo of a material weighted by the host star's spectrum."""
    if material == "snow":
        return _by_host(SHIELDS_SNOW, star_temperature_k)
    if material == "blue_ice":
        return _by_host(SHIELDS_BLUE_ICE, star_temperature_k)
    if material == "sea_ice":
        return (_by_host(SHIELDS_SNOW, star_temperature_k) + _by_host(SHIELDS_BLUE_ICE, star_temperature_k)) / 2
    return FLAT[material]


def ocean(zenith_deg: float) -> float:
    """Open water by incidence angle (Fresnel), linear between whole degrees."""
    z = min(89.0, max(0.0, zenith_deg))
    i = min(88, int(math.floor(z)))
    w = z - i
    return (_FRESNEL_PERCENT[i] * (1 - w) + _FRESNEL_PERCENT[i + 1] * w) / 100.0
