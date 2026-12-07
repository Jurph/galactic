"""Real stars: the IAU-named stars, every known exoplanet host and the 25 pc census, at their measured
positions with their measured properties (REAL-STARS.md, phase 1).

`python -m galactic.realstars build` downloads the sources and writes two committed tables,
data/real-stars.csv and data/real-planets.csv, plus data/real-stars-report.md. Raw downloads are kept
in data/real-stars-sources.json.gz (not committed): an interrupted build resumes from it, and
`remerge` redoes the merge offline. Every field names its source; empty means unknown (the generator
fills it later and marks it estimated). Generation never touches the network.

Sources: IAU Catalog of Star Names (WGSN table on exopla.net) [93]; CNS5 [88] (GAVO TAP); NASA
Exoplanet Archive `pscomppars` [82]; Gaia DR3 [91], the new Hipparcos reduction [92] and the original
Hipparcos catalogue (spectral types), all from the ESA Gaia archive TAP.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import gzip
import html
import io
import json
import math
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable
from dataclasses import dataclass, field, fields
from pathlib import Path

from .galaxy import MILKY_WAY, GalaxySpec
from .stars import sun_position_pc

DATA = Path(__file__).resolve().parents[2] / "data"
STARS_CSV = DATA / "real-stars.csv"
PLANETS_CSV = DATA / "real-planets.csv"
REPORT = DATA / "real-stars-report.md"
SOURCES_CACHE = DATA / "real-stars-sources.json.gz"  # raw downloads for `remerge`; not committed

IAU_NAMES_URL = "https://exopla.net/star-names/modern-iau-star-names/"
NASA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap"
GAVO_TAP = "https://dc.g-vo.org/tap"
USER_AGENT = "galactic-realstars/1 (https://github.com/Jurph/galactic)"
MIN_PARALLAX_OVER_ERROR = 10.0  # preferred distances
LOW_PARALLAX_OVER_ERROR = 3.0  # accepted as a last resort, flagged "(low precision)" with its error
BATCH = 800

# ICRS (J2000) to Galactic: the IAU 1958 definition as realised for J2000 (Hipparcos vol. 1, sect. 1.5.3).
_ICRS_TO_GALACTIC = (
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (+0.4941094278755837, -0.4448296299600112, +0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, +0.4559837761750669),
)


# ============================================================================
# Coordinates
# ============================================================================
def galactic_lb(ra_deg: float, dec_deg: float) -> tuple[float, float]:
    """ICRS right ascension and declination (degrees) to Galactic longitude and latitude (degrees)."""
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    v = (math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec))
    x, y, z = (sum(m * c for m, c in zip(row, v)) for row in _ICRS_TO_GALACTIC)
    return math.degrees(math.atan2(y, x)) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, z))))


def galactocentric_pc(l_deg: float, b_deg: float, distance_pc: float,
                      spec: GalaxySpec = MILKY_WAY) -> tuple[float, float, float]:
    """Galactic (l, b, d) to the project frame: Galactic Centre at the origin, Sol at +x, z towards the
    North Galactic Pole, y towards l = 270° (right-handed; the Galaxy rotates towards -y at Sol)."""
    sx, sy, sz = sun_position_pc(spec)
    l, b = math.radians(l_deg), math.radians(b_deg)
    return (sx - distance_pc * math.cos(b) * math.cos(l),
            sy - distance_pc * math.cos(b) * math.sin(l),
            sz + distance_pc * math.sin(b))


# ============================================================================
# Downloads
# ============================================================================
def _fetch(url: str, data: bytes | None = None, attempts: int = 6) -> str:
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=300) as response:
                return response.read().decode("utf-8", "replace")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            if attempt == attempts - 1 or (isinstance(error, urllib.error.HTTPError) and error.code < 500):
                raise
            time.sleep(5 * 2**attempt)  # archives answer 503 under load: wait 5, 10, 20, 40, 80 s
    raise AssertionError("unreachable")


def tap(base: str, adql: str) -> list[dict[str, str]]:
    """Run an ADQL query on a TAP service (synchronous, CSV) and return rows of strings."""
    body = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}).encode()
    text = _fetch(base.rstrip("/") + "/sync", body)
    return list(csv.DictReader(io.StringIO(text)))


def _chunks(items: list, size: int = BATCH) -> Iterable[list]:
    for start in range(0, len(items), size):
        yield items[start:start + size]


def iau_names() -> list[dict[str, str]]:
    """The WGSN table: proper name, designation, HIP, Bayer ID, RA, Dec, date of adoption."""
    page = _fetch(IAU_NAMES_URL)
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S)
    cells = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
             for r in rows]
    header = cells[0]
    if header[:4] != ["proper names", "NEC+", "Designation", "HIP"]:
        raise ValueError(f"the IAU star-name table changed layout: {header}")
    return [dict(zip(header, c)) for c in cells[1:] if len(c) == len(header) and c[0] and c[0] != header[0]]


NASA_COLUMNS = ("pl_name,pl_letter,hostname,hip_name,hd_name,gaia_dr3_id,sy_snum,sy_pnum,sy_dist,st_teff,st_met,"
                "st_age,st_mass,st_rad,st_lum,st_spectype,pl_bmasse,pl_bmassprov,pl_rade,pl_orbsmax,pl_orbper,"
                "pl_orbeccen,pl_orbincl,discoverymethod,disc_year,ra,dec")


def nasa_planets() -> list[dict[str, str]]:
    return tap(NASA_TAP, f"select {NASA_COLUMNS} from pscomppars")


def cns5() -> list[dict[str, str]]:
    return tap(GAVO_TAP, "select cns5_id, gj_id, component_id, n_components, primary_flag, gaia_edr3_id, hip_id, "
                         "ra, dec, parallax, parallax_error, g_mag from cns5.main where gj_id is null or gj_id != 'Sun'")


def positional_matches(names: list[dict[str, str]], known_hosts: set[str]) -> dict[str, tuple[int | None, int | None]]:
    """(HIP, Gaia DR3) for IAU-named stars that come without a HIP number or archive host: the brightest
    Hipparcos star within 30″ for naked-eye stars, else the brightest Gaia source within 3″."""
    out = {}
    for row in names:
        ra, dec, mag = _num(row["RA"]), _num(row["DEC"]), _num(row["mag"])
        if _hip(row["HIP"]) or row["Designation"].lower() in known_hosts or ra is None or dec is None:
            continue
        hip = gaia_id = None
        if mag is not None and mag <= 9:
            found = tap(GAIA_TAP, "select top 1 hip from public.hipparcos_newreduction where 1 = CONTAINS("
                                  f"POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {30 / 3600})) order by hp_mag")
            hip = int(found[0]["hip"]) if found else None
        if hip is None:
            found = tap(GAIA_TAP, "select top 1 source_id from gaiadr3.gaia_source where 1 = CONTAINS("
                                  f"POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {3 / 3600})) order by phot_g_mean_mag")
            gaia_id = int(found[0]["source_id"]) if found else None
        if hip or gaia_id:
            out[row["proper names"]] = (hip, gaia_id)
        time.sleep(1)  # one cone search at a time, gently: the Gaia archive throttles bursts
    return out


def gaia_for_hip(hips: list[int]) -> dict[int, int]:
    """HIP number -> Gaia DR3 source_id (best neighbour)."""
    out = {}
    for chunk in _chunks(hips):
        for row in tap(GAIA_TAP, "select original_ext_source_id, source_id from gaiadr3.hipparcos2_best_neighbour "
                                 f"where original_ext_source_id in ({','.join(map(str, chunk))})"):
            out[int(row["original_ext_source_id"])] = int(row["source_id"])
    return out


def gaia_records(source_ids: list[int]) -> dict[int, dict[str, str]]:
    """Astrometry and astrophysical parameters for Gaia DR3 sources."""
    out = {}
    for chunk in _chunks(source_ids):
        ids = ",".join(map(str, chunk))
        for row in tap(GAIA_TAP, "select g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.phot_g_mean_mag, "
                                 "a.teff_gspphot, a.mh_gspphot, a.teff_gspspec, a.mh_gspspec, a.age_flame, a.mass_flame, "
                                 "a.radius_flame, a.lum_flame, a.spectraltype_esphs "
                                 "from gaiadr3.gaia_source as g left outer join gaiadr3.astrophysical_parameters as a "
                                 f"on a.source_id = g.source_id where g.source_id in ({ids})"):
            out[int(row["source_id"])] = row
    return out


def hipparcos_records(hips: list[int]) -> dict[int, dict[str, str]]:
    """New-reduction astrometry [92] joined with the original catalogue's HD number and spectral type."""
    out = {}
    for chunk in _chunks(hips):
        ids = ",".join(map(str, chunk))
        for row in tap(GAIA_TAP, "select n.hip, n.ra, n.dec, n.plx, n.e_plx, n.b_v, o.hd, o.sptype, o.vmag "
                                 "from public.hipparcos_newreduction as n left outer join public.hipparcos as o "
                                 f"on o.hip = n.hip where n.hip in ({ids})"):
            out[int(row["hip"])] = row
    return out


# ============================================================================
# Merge
# ============================================================================
def _num(value: str | None) -> float | None:
    try:
        number = float(value) if value not in (None, "") else None
    except ValueError:
        return None
    return number if number is not None and math.isfinite(number) else None


def _hip(value: str | None) -> int | None:
    match = re.fullmatch(r"\s*(?:HIP\s*)?(\d+)\s*[A-Za-z]?\s*", value or "")
    return int(match.group(1)) if match else None


def _gaia(value: str | None) -> int | None:
    match = re.search(r"(\d{6,})", value or "")
    return int(match.group(1)) if match else None


@dataclass
class RealStarRow:
    """One star as written to data/real-stars.csv. *_src fields name the source of the value beside them."""

    code: str = ""
    name: str = ""
    iau_name: str = ""
    hip: int | None = None
    gaia_dr3: int | None = None
    hd: str = ""
    gj: str = ""
    cns5_id: str = ""
    host_name: str = ""
    component: str = ""
    system_stars: int | None = None
    ra_deg: float | None = None
    dec_deg: float | None = None
    distance_pc: float | None = None
    distance_src: str = ""
    distance_error_pc: float | None = None
    l_deg: float | None = None
    b_deg: float | None = None
    temperature_k: float | None = None
    temperature_src: str = ""
    metallicity_dex: float | None = None
    metallicity_src: str = ""
    age_gyr: float | None = None
    age_src: str = ""
    mass_solar: float | None = None
    mass_src: str = ""
    radius_solar: float | None = None
    radius_src: str = ""
    luminosity_solar: float | None = None
    luminosity_src: str = ""
    spectral_type: str = ""
    spectral_type_src: str = ""
    color_bv: float | None = None  # Hipparcos B-V: a measured colour for stars without a temperature
    g_mag: float | None = None  # Gaia G apparent magnitude: with the distance, a luminosity for faint stars
    planets: int = 0
    _sources: set[str] = field(default_factory=set, repr=False)


SEQUENCE = "OBAFGKMLTY"  # spectral classes, hot to cold (L, T, Y: brown dwarfs)
# Each class's temperature span (K), for placing a temperature on the same scale as a spectral type.
CLASS_SPANS_K = (("O", 30000, 50000), ("B", 10000, 30000), ("A", 7500, 10000), ("F", 6000, 7500),
                 ("G", 5200, 6000), ("K", 3700, 5200), ("M", 2400, 3700), ("L", 1300, 2400), ("T", 500, 1300))
COLOUR_RELIABLE_FROM_BV = 0.3  # bluer than this, reddening and the flat blue end make B−V say little
TOLERANCE_CLASSES = 1.0
GIANT_REDDER_TOLERANCE_CLASSES = 1.5  # giants and supergiants are redder than dwarfs of the same type
_GIANT = re.compile(r"(?:^|[\d.\s:])(?:Ia|Iab|Ib|II|III)(?![IV])")
_VARIABLE = re.compile(r"var|\de\b|\de-", re.IGNORECASE)  # variable or emission-line: one-epoch colours mislead


def sequence_of_temperature(temperature_k: float) -> float:
    """Position on the spectral sequence (O0 = 0, B0 = 1, …), log-interpolated within each class."""
    for index, (_, floor, top) in enumerate(CLASS_SPANS_K):
        if temperature_k >= floor or index == len(CLASS_SPANS_K) - 1:
            clamped = min(max(temperature_k, floor), top)
            return index + math.log(top / clamped) / math.log(top / floor)
    raise AssertionError("unreachable")


def sequence_of_type(spectral_type: str) -> float | None:
    """Position of an MK type on the same scale ('B0.5Iab' → 1.05, 'K2 III' → 5.2); None for white dwarfs
    and unparseable types. A missing subclass counts as 5."""
    match = re.match(r"\s*(?:sd|esd|usd)?([OBAFGKMLTY])(\d+(?:\.\d+)?)?", spectral_type or "")
    if not match:
        return None
    return SEQUENCE.index(match.group(1)) + float(match.group(2) or 5) / 10


def temperature_of_bv(bv: float) -> float:
    """B−V colour to effective temperature, Ballesteros (2012) [94]."""
    return 4600.0 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62))


def reconcile(star: "RealStarRow", notes: list[str]) -> None:
    """Drop values that contradict the star's other measurements by more than one spectral class: a
    spectral type against the B−V colour (composite entries such as Capella's 'M1: comp'), then a Gaia
    temperature against the spectral type or colour (GSP-Phot fails for bright, giant and hot stars)."""
    by_type = sequence_of_type(star.spectral_type)
    by_colour = (sequence_of_temperature(temperature_of_bv(star.color_bv))
                 if star.color_bv is not None and star.color_bv >= COLOUR_RELIABLE_FROM_BV
                 and not _VARIABLE.search(star.spectral_type) else None)
    if by_type is not None and by_colour is not None:
        redder = by_colour - by_type  # > 0: the colour is cooler than the type
        tolerance = (GIANT_REDDER_TOLERANCE_CLASSES if redder > 0 and _GIANT.search(star.spectral_type)
                     else TOLERANCE_CLASSES)
        if abs(redder) > tolerance:
            notes.append(f"{star.name}: spectral type {star.spectral_type} ({star.spectral_type_src}) contradicts "
                         f"B−V {star.color_bv:g}; spectral type dropped")
            star.spectral_type, star.spectral_type_src, by_type = "", "", None
    reference = by_type if by_type is not None else by_colour
    if star.temperature_k is not None and star.temperature_src.startswith("Gaia") and reference is not None \
            and abs(sequence_of_temperature(star.temperature_k) - reference) > TOLERANCE_CLASSES:
        notes.append(f"{star.name}: {star.temperature_src} temperature {star.temperature_k:.0f} K contradicts "
                     f"{'spectral type ' + star.spectral_type if by_type is not None else f'B−V {star.color_bv:g}'}; "
                     "temperature dropped")
        star.temperature_k, star.temperature_src = None, ""


COMPANION_SEPARATION_DEG = 60 / 3600
COMPANION_DISTANCE_AGREEMENT = 0.10


def share_companion_distances(stars: list["RealStarRow"], notes: list[str]) -> None:
    """Components of one system share one distance: stars within 60″ on the sky whose distances agree to
    10% and within twice the larger uncertainty take the more precise one (α Centauri B's Hipparcos
    parallax agrees with A's at 1.6σ but is six times less precise). Measurements that disagree (Sirius A
    and B, 3σ apart) each keep their own."""
    cells: dict[tuple[int, int], list[RealStarRow]] = {}
    for star in stars:
        cells.setdefault((int(star.ra_deg * 60), int(star.dec_deg * 60)), []).append(star)
    for star in stars:
        cx, cy = int(star.ra_deg * 60), int(star.dec_deg * 60)
        for other in (o for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o in cells.get((cx + dx, cy + dy), ())):
            if other is star or other.distance_error_pc is None or other.distance_pc == star.distance_pc:
                continue
            separation = math.degrees(math.acos(min(1.0, math.sin(math.radians(star.dec_deg)) * math.sin(math.radians(other.dec_deg))
                                                 + math.cos(math.radians(star.dec_deg)) * math.cos(math.radians(other.dec_deg))
                                                 * math.cos(math.radians(star.ra_deg - other.ra_deg)))))
            gap = abs(star.distance_pc - other.distance_pc)
            agree = gap <= COMPANION_DISTANCE_AGREEMENT * min(star.distance_pc, other.distance_pc) and (
                star.distance_error_pc is None or gap <= 2 * max(star.distance_error_pc, other.distance_error_pc))
            if separation <= COMPANION_SEPARATION_DEG and agree and (
                    star.distance_error_pc is None or other.distance_error_pc < star.distance_error_pc):
                notes.append(f"{star.name}: distance {star.distance_pc:.4g} pc ({star.distance_src}) replaced by its "
                             f"companion {other.name}'s {other.distance_pc:.4g} pc ({other.distance_src}); distance replaced")
                star.distance_pc, star.distance_src = other.distance_pc, f"{other.distance_src} (companion {other.code})"
                star.distance_error_pc = other.distance_error_pc


def _first(*candidates: tuple[float | None, str]) -> tuple[float | None, str]:
    for value, source in candidates:
        if value is not None:
            return value, source
    return None, ""


def _from_parallax(plx: float | None, err: float | None, source: str,
                   minimum: float = LOW_PARALLAX_OVER_ERROR) -> tuple[float | None, str]:
    """Distance (pc) from a parallax (mas) measured at ≥ `minimum` times its error, else None."""
    return (1000.0 / plx, source) if plx and plx > 0 and err and plx / err >= minimum else (None, source)


def merge(names: list[dict], planets: list[dict], census: list[dict], gaia: dict[int, dict],
          hipparcos: dict[int, dict], hip_to_gaia: dict[int, int],
          positional: dict[str, tuple[int | None, int | None]] | None = None,
          ) -> tuple[list[RealStarRow], list[dict], list[str]]:
    """One row per star, keyed by Gaia DR3 ID, else HIP, else archive host name. Returns stars, the
    planet rows (with their host's code) and report lines for anything skipped."""
    stars: dict[str, RealStarRow] = {}
    alias: dict[str, str] = {}  # every known identifier -> the star's key
    notes: list[str] = []
    positional = positional or {}

    def key_for(gaia_id: int | None, hip: int | None, host: str = "", fallback: str = "") -> str:
        gaia_id = gaia_id or (hip_to_gaia.get(hip) if hip else None)
        for ident in (f"gaia:{gaia_id}" if gaia_id else "", f"hip:{hip}" if hip else "", f"host:{host}" if host else ""):
            if ident and ident in alias:
                key = alias[ident]
                break
        else:
            key = (f"gaia:{gaia_id}" if gaia_id else f"hip:{hip}" if hip else f"host:{host}" if host
                   else f"other:{fallback}")
            stars[key] = RealStarRow(hip=hip, gaia_dr3=gaia_id)
        star = stars[key]
        star.gaia_dr3 = star.gaia_dr3 or gaia_id
        star.hip = star.hip or hip
        for ident in (f"gaia:{star.gaia_dr3}" if star.gaia_dr3 else "", f"hip:{star.hip}" if star.hip else "",
                      f"host:{host}" if host else ""):
            if ident:
                alias[ident] = key
        return key

    for row in census:
        star = stars[key_for(_gaia(row["gaia_edr3_id"]), _hip(row["hip_id"]), fallback=f"CNS5 {row['cns5_id']}")]
        star.cns5_id, star.gj = row["cns5_id"], (f"GJ {row['gj_id']}" if row["gj_id"] else "")
        star.component = row["component_id"] or star.component
        star.g_mag = _num(row["g_mag"])
        star.system_stars = int(row["n_components"]) if row["n_components"] else star.system_stars
        star._sources.add("CNS5")
        plx = _num(row["parallax"])
        if plx and plx > 0 and not star.ra_deg:
            star.ra_deg, star.dec_deg = _num(row["ra"]), _num(row["dec"])
            star.distance_pc, star.distance_src = 1000.0 / plx, "CNS5"
            plx_error = _num(row["parallax_error"])
            star.distance_error_pc = plx_error * star.distance_pc ** 2 / 1000.0 if plx_error else None

    hosts: dict[str, dict] = {}
    for row in planets:
        hosts.setdefault(row["hostname"], row)
    for host, row in hosts.items():
        star = stars[key_for(_gaia(row["gaia_dr3_id"]), _hip(row["hip_name"]), host)]
        star.host_name, star.hd = host, star.hd or row["hd_name"]
        star.system_stars = star.system_stars or (int(row["sy_snum"]) if row["sy_snum"] else None)
        star._sources.add("NASA")

    by_designation = {row["hostname"].lower(): row["hostname"] for row in hosts.values()}
    # Names catalogued under their own HIP number first, so a companion matched only by position
    # (Siwarha beside Betelgeuse) never takes the catalogued star's code.
    for row in sorted(names, key=lambda r: _hip(r["HIP"]) is None):
        hip = _hip(row["HIP"])
        host = by_designation.get(row["Designation"].lower(), "")
        matched_hip, matched_gaia = positional.get(row["proper names"], (None, None))
        hip = hip or matched_hip
        if not hip and not host and not matched_gaia and not (_num(row["RA"]) is not None and _num(row["DEC"]) is not None):
            notes.append(f"IAU name {row['proper names']}: no HIP, archive host or position; skipped")
            continue
        key = (key_for(matched_gaia, hip, host) if (hip or host or matched_gaia) else f"iau:{row['proper names']}")
        if key not in stars:
            stars[key] = RealStarRow()
        if stars[key].iau_name and stars[key].iau_name != row["proper names"]:
            # a second named component unresolved by the catalogues (Heka beside Meissa): its own row
            twin = stars[key]
            key = f"iau:{row['proper names']}"
            stars[key] = RealStarRow(hip=twin.hip, gaia_dr3=twin.gaia_dr3)
        star = stars[key]
        star.iau_name = row["proper names"]
        star._sources.add("IAU")
        if star.ra_deg is None:
            star.ra_deg, star.dec_deg = _num(row["RA"]), _num(row["DEC"])

    for star in stars.values():
        g = gaia.get(star.gaia_dr3 or -1, {})
        h = hipparcos.get(star.hip or -1, {})
        host = hosts.get(star.host_name, {})
        if g:
            star.ra_deg, star.dec_deg = _num(g["ra"]), _num(g["dec"])
        elif h and star.ra_deg is None:
            star.ra_deg, star.dec_deg = _num(h["ra"]), _num(h["dec"])
        elif host and star.ra_deg is None:
            star.ra_deg, star.dec_deg = _num(host["ra"]), _num(host["dec"])
        g_plx, g_poe = _num(g.get("parallax")), _num(g.get("parallax_over_error"))
        g_err = g_plx / g_poe if g_plx and g_poe else None
        h_plx, h_err = _num(h.get("plx")), _num(h.get("e_plx"))
        low_precision = sorted(  # last resort, most precise first: distant supergiants (Deneb, Betelgeuse)
            [(h_plx / h_err if h_plx and h_err else 0.0, _from_parallax(h_plx, h_err, "Hipparcos (low precision)")),
             (g_poe or 0.0, _from_parallax(g_plx, g_err, "Gaia DR3 (low precision)"))], key=lambda c: -c[0])
        cns5_error = star.distance_error_pc
        distance = _first(
            _from_parallax(g_plx, g_err, "Gaia DR3", MIN_PARALLAX_OVER_ERROR),
            (star.distance_pc if star.distance_src == "CNS5" else None, "CNS5"),  # curated within 25 pc
            _from_parallax(h_plx, h_err, "Hipparcos", MIN_PARALLAX_OVER_ERROR),
            (_num(host.get("sy_dist")), "NASA"),
            *(candidate for _, candidate in low_precision),
        )
        star.distance_pc, star.distance_src = distance
        error = {"Gaia DR3": g_err, "Hipparcos": h_err}.get(star.distance_src.removesuffix(" (low precision)"))
        star.distance_error_pc = (error * star.distance_pc ** 2 / 1000.0 if error and star.distance_pc
                                  else cns5_error if star.distance_src == "CNS5" else None)
        star.temperature_k, star.temperature_src = _first(
            (_num(g.get("teff_gspspec")), "Gaia GSP-Spec"), (_num(g.get("teff_gspphot")), "Gaia GSP-Phot"),
            (_num(host.get("st_teff")), "NASA"))
        star.metallicity_dex, star.metallicity_src = _first(
            (_num(g.get("mh_gspspec")), "Gaia GSP-Spec"), (_num(g.get("mh_gspphot")), "Gaia GSP-Phot"),
            (_num(host.get("st_met")), "NASA"))
        star.age_gyr, star.age_src = _first((_num(g.get("age_flame")), "Gaia FLAME"), (_num(host.get("st_age")), "NASA"))
        star.mass_solar, star.mass_src = _first((_num(host.get("st_mass")), "NASA"), (_num(g.get("mass_flame")), "Gaia FLAME"))
        star.radius_solar, star.radius_src = _first((_num(host.get("st_rad")), "NASA"), (_num(g.get("radius_flame")), "Gaia FLAME"))
        log_l = _num(host.get("st_lum"))
        star.luminosity_solar, star.luminosity_src = _first(
            (10 ** log_l if log_l is not None else None, "NASA"), (_num(g.get("lum_flame")), "Gaia FLAME"))
        for value, source in ((host.get("st_spectype", ""), "NASA"), (h.get("sptype", ""), "Hipparcos"),
                              (g.get("spectraltype_esphs", ""), "Gaia ESP-HS")):
            if value and value.strip():
                star.spectral_type, star.spectral_type_src = value.strip(), source
                break
        star.color_bv = _num(h.get("b_v")) or None  # Hipparcos writes 0 for a missing colour
        star.g_mag = _num(g.get("phot_g_mean_mag")) or star.g_mag
        if h.get("hd") and not star.hd:
            star.hd = f"HD {h['hd']}"
        if star.distance_pc is not None and star.ra_deg is not None:
            star.l_deg, star.b_deg = galactic_lb(star.ra_deg, star.dec_deg)
        star.code = (f"HIP {star.hip}" if star.hip else f"Gaia DR3 {star.gaia_dr3}" if star.gaia_dr3
                     else star.host_name or star.iau_name or f"CNS5 {star.cns5_id}")
        star.name = star.iau_name or star.host_name or star.gj or star.hd or star.code
        reconcile(star, notes)

    kept = []
    for star in stars.values():
        if star.distance_pc is None or star.l_deg is None:
            notes.append(f"{star.name}: no usable distance or position; skipped")
        else:
            kept.append(star)
    share_companion_distances(kept, notes)
    codes: dict[str, RealStarRow] = {}
    for star in kept:
        base, suffixes = star.code, iter([*([star.component] if star.component else []), *"BCDEFGH"])
        while star.code in codes:  # two components sharing one HIP number, or two IAU names on one star
            star.code = f"{base} {next(suffixes)}"
        codes[star.code] = star
    host_codes = {star.host_name: star.code for star in kept if star.host_name}
    planet_rows = []
    for row in planets:
        code = host_codes.get(row["hostname"])
        if code is None:
            notes.append(f"planet {row['pl_name']}: host {row['hostname']} skipped")
            continue
        codes[code].planets += 1
        planet_rows.append({"host_code": code, **{k: row[k] for k in (
            "pl_name", "pl_letter", "pl_bmasse", "pl_bmassprov", "pl_rade", "pl_orbsmax", "pl_orbper",
            "pl_orbeccen", "pl_orbincl", "discoverymethod", "disc_year")}})
    kept.sort(key=lambda s: (s.distance_pc, s.code))
    planet_rows.sort(key=lambda p: (p["host_code"], p["pl_name"]))
    return kept, planet_rows, notes


# ============================================================================
# Build
# ============================================================================
def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return format(value, ".7g")
    return str(value)


def write_tables(stars: list[RealStarRow], planets: list[dict], header: list[str]) -> None:
    columns = [f.name for f in fields(RealStarRow) if not f.name.startswith("_")]
    with STARS_CSV.open("w", newline="", encoding="utf-8") as out:
        out.writelines(f"# {line}\n" for line in header)
        writer = csv.writer(out)
        writer.writerow(columns)
        writer.writerows([_cell(getattr(s, c)) for c in columns] for s in stars)
    with PLANETS_CSV.open("w", newline="", encoding="utf-8") as out:
        out.writelines(f"# {line}\n" for line in header)
        writer = csv.DictWriter(out, fieldnames=list(planets[0]))
        writer.writeheader()
        writer.writerows(planets)


def read_stars(path: Path = STARS_CSV) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as source:
        return list(csv.DictReader(line for line in source if not line.startswith("#")))


def report(stars: list[RealStarRow], planets: list[dict], notes: list[str], header: list[str]) -> str:
    def share(predicate) -> str:
        n = sum(1 for s in stars if predicate(s))
        return f"{n} ({100 * n / len(stars):.0f}%)"
    dropped = [note for note in notes if note.endswith((" dropped", " replaced"))]
    skipped = [note for note in notes if not note.endswith((" dropped", " replaced"))]
    lines = ["# Real stars: build report", "", *[f"- {line}" for line in header], "",
             f"Stars: {len(stars)}; planets: {len(planets)}.", "",
             "| Field | Known for |", "|---|---|",
             f"| IAU name | {share(lambda s: s.iau_name)} |",
             f"| within 25 pc (CNS5) | {share(lambda s: s.cns5_id)} |",
             f"| exoplanet host | {share(lambda s: s.planets)} |",
             f"| temperature | {share(lambda s: s.temperature_k is not None)} |",
             f"| metallicity | {share(lambda s: s.metallicity_dex is not None)} |",
             f"| age | {share(lambda s: s.age_gyr is not None)} |",
             f"| mass | {share(lambda s: s.mass_solar is not None)} |",
             f"| spectral type | {share(lambda s: s.spectral_type)} |", "",
             "Distances by source: " + ", ".join(f"{src} {n}" for src, n in sorted(
                 _count(s.distance_src for s in stars).items())), "",
             f"## Skipped ({len(skipped)})", "", *[f"- {note}" for note in skipped], "",
             f"## Conflicting values dropped or replaced ({len(dropped)})", "", *[f"- {note}" for note in dropped], ""]
    return "\n".join(lines)


def _count(values: Iterable[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for value in values:
        out[value] = out.get(value, 0) + 1
    return out


def download() -> dict:
    """Every source table this build needs, as plain rows. Each stage is saved to SOURCES_CACHE as soon
    as it finishes, so a build interrupted by an archive outage resumes where it stopped; a finished
    cache is marked complete, and the next build downloads everything afresh."""
    sources = load_sources() if SOURCES_CACHE.exists() else {}
    if sources.get("complete"):
        sources = {}
    sources.setdefault("downloaded", datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d"))

    def stage(name: str, label: str, fetch):
        if name not in sources:
            print(label, flush=True)
            sources[name] = fetch()
            save_sources(sources)
        return sources[name]

    names = stage("names", "IAU names…", iau_names)
    planets = stage("planets", "NASA Exoplanet Archive…", nasa_planets)
    census = stage("census", "CNS5…", cns5)
    hips = sorted({h for h in [*(_hip(r["HIP"]) for r in names), *(_hip(r["hip_name"]) for r in planets),
                               *(_hip(r["hip_id"]) for r in census)] if h})
    hip_to_gaia = stage("hip_to_gaia", f"Gaia DR3 cross-match for {len(hips)} HIP stars…", lambda: gaia_for_hip(hips))
    positional = stage("positional", "Positional matches for IAU names without a HIP number…",
                       lambda: positional_matches(names, {r["hostname"].lower() for r in planets}))
    extra_hips = sorted({h for h, _ in positional.values() if h} - set(hips))
    hip_to_gaia = hip_to_gaia | stage("hip_to_gaia_extra", f"Gaia DR3 cross-match for {len(extra_hips)} more…",
                                      lambda: gaia_for_hip(extra_hips))
    gaia_ids = sorted({g for g in [*(_gaia(r["gaia_dr3_id"]) for r in planets), *(_gaia(r["gaia_edr3_id"]) for r in census),
                                   *hip_to_gaia.values(), *(g for _, g in positional.values())] if g})
    gaia = stage("gaia", f"Gaia DR3 records for {len(gaia_ids)} sources…", lambda: gaia_records(gaia_ids))
    hipparcos = stage("hipparcos", f"Hipparcos records for {len(hips) + len(extra_hips)} stars…",
                      lambda: hipparcos_records(hips + extra_hips))
    sources["complete"] = True
    save_sources(sources)
    return {"downloaded": sources["downloaded"], "names": names, "planets": planets, "census": census,
            "gaia": gaia, "hipparcos": hipparcos, "hip_to_gaia": hip_to_gaia, "positional": positional}


def save_sources(sources: dict) -> None:
    DATA.mkdir(exist_ok=True)
    with gzip.open(SOURCES_CACHE, "wt", encoding="utf-8") as out:
        json.dump(sources, out)


def load_sources() -> dict:
    with gzip.open(SOURCES_CACHE, "rt", encoding="utf-8") as source:
        raw = json.load(source)
    for table in ("gaia", "hipparcos", "hip_to_gaia", "hip_to_gaia_extra"):  # JSON object keys are strings
        if table in raw:
            raw[table] = {int(k): v for k, v in raw[table].items()}
    if "positional" in raw:
        raw["positional"] = {k: tuple(v) for k, v in raw["positional"].items()}
    return raw


def cached_sources() -> dict:
    """The last complete download, for `remerge`."""
    raw = load_sources()
    if not raw.get("complete"):
        raise SystemExit("the last build did not finish downloading; run `build` again to resume it")
    return {**raw, "hip_to_gaia": raw["hip_to_gaia"] | raw.get("hip_to_gaia_extra", {})}


def build(sources: dict) -> None:
    s = sources
    stars, planet_rows, notes = merge(s["names"], s["planets"], s["census"], s["gaia"], s["hipparcos"],
                                      s["hip_to_gaia"], s["positional"])
    header = [f"Sources downloaded {s['downloaded']} by python -m galactic.realstars build",
              f"IAU Catalog of Star Names: {len(s['names'])} names ({IAU_NAMES_URL})",
              f"NASA Exoplanet Archive pscomppars: {len(s['planets'])} planets",
              f"CNS5 (GAVO cns5.main): {len(s['census'])} objects",
              "Gaia DR3 (gaia_source, astrophysical_parameters, hipparcos2_best_neighbour); Hipparcos new reduction "
              "and original catalogue, all from the ESA Gaia archive"]
    DATA.mkdir(exist_ok=True)
    write_tables(stars, planet_rows, header)
    REPORT.write_text(report(stars, planet_rows, notes, header), encoding="utf-8")
    print(f"{len(stars)} stars, {len(planet_rows)} planets, {len(notes)} skipped → {STARS_CSV.name}, "
          f"{PLANETS_CSV.name}, {REPORT.name}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m galactic.realstars", description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["build", "remerge"],
                        help="build: download every source, then merge; remerge: merge the last download again")
    if parser.parse_args(argv).command == "build":
        sources = download()
    else:
        sources = cached_sources()
    build(sources)


if __name__ == "__main__":
    main()
