"""Contracts for the star layer, metallicity, oxygen and the atlas search."""

from collections import Counter

import pytest

from galactic.atlas import PRESETS, Atlas, ensure_built, find, nearby_sectors
from galactic.atmospheres import oxygen_atmosphere
from galactic.galaxy import MILKY_WAY
from galactic.procgen import SeededRandom, generate_planet_type
from galactic.stars import RealStar, kroupa_mass, main_sequence_star, sector_of, sector_stars, sun_position_pc


def test_sectors_are_the_same_every_time_and_hold_the_local_census():
    sector = sector_of(sun_position_pc())
    first, again = sector_stars(sector), sector_stars(sector)
    assert first == again and 40 < len(first) < 200  # CNS5's ~0.080 stars/pc³ in a 10 pc cube
    sun = main_sequence_star("Sun", 1.0)
    assert sun.spectral_class == "G" and sun.luminosity_solar == pytest.approx(1.0)
    rng = SeededRandom(3, "imf")
    classes = Counter(main_sequence_star("x", kroupa_mass(rng)).spectral_class for _ in range(20000))
    assert classes["M"] / 20000 > 0.65 and classes["G"] < classes["K"] < classes["M"]  # red dwarfs dominate


def test_massive_old_stars_have_left_the_main_sequence():
    sun = sun_position_pc()
    sector = sector_of((sun[0] + 40, sun[1], sun[2]))
    records = [r for r in sector_stars(sector) if not isinstance(r, RealStar)]
    assert records
    assert all(r.remnant == (r.age_gyr > 10 * r.mass_solar / r.star().luminosity_solar) for r in records)
    handed_out = [r for _, stars in nearby_sectors(sun_position_pc(), 20, MILKY_WAY) for _, r in stars]
    assert handed_out and not any(r.remnant for r in handed_out)  # searches only see main-sequence stars


def test_metal_rich_stars_make_more_giants():
    def giant_share(metallicity: float) -> float:
        rng = SeededRandom(7, f"feh{metallicity}")
        return sum(generate_planet_type(rng, 5.0, "G", metallicity) == "GG" for _ in range(4000)) / 4000
    assert giant_share(0.3) > 1.5 * giant_share(0.0) > 2 * giant_share(-0.3)


def test_oxygen_needs_time_and_m_dwarfs_make_it_without_life():
    def kinds(insolation: float, **kw) -> Counter:
        rng = SeededRandom(11, str(kw))
        return Counter(oxygen_atmosphere(rng, planet_type="TE", insolation_earth=insolation, **kw) for _ in range(2000))
    young = kinds(1.0, star_temperature_k=5772, water_coverage=0.7, age_years=1.0e9)
    old = kinds(1.0, star_temperature_k=5772, water_coverage=0.7, age_years=8.0e9)
    dry = kinds(1.0, star_temperature_k=5772, water_coverage=0.0, age_years=8.0e9)
    m_dwarf = kinds(0.6, star_temperature_k=3200, water_coverage=0.7, age_years=8.0e9)  # inside its habitable zone
    assert young["N2_O2"] == 0 and old["N2_O2"] > 500 and dry["N2_O2"] == 0
    assert m_dwarf["O2"] > 300 and old["O2"] == 0


def test_search_returns_the_nearest_matches_exactly(tmp_path):
    atlas = Atlas(tmp_path / "atlas.sqlite")
    magma = PRESETS["magma"]
    found = find(magma, count=2, radius_pc=8, atlas=atlas)
    assert len(found) == 2 and found[0].distance_pc <= found[1].distance_pc
    # Brute force: build and judge every main-sequence star nearer than the 2nd match; only the 1st may match.
    nearer = [r for _, stars in nearby_sectors(sun_position_pc(), found[1].distance_pc, atlas.spec)
              for d, r in stars if d < found[1].distance_pc]
    summaries = ensure_built(atlas, nearer)
    assert [r.code for r in nearer if any(magma.match(b) for b in summaries[r.code])] == [found[0].record.code]
