"""Real-star coordinates and cross-matching (no network)."""

import math

import pytest

from galactic.galaxy import MILKY_WAY
from galactic.generate import AU_KM, M_EARTH, generate_system_for
from galactic.real_multiples import real_families
from galactic.realstars import (RealStarRow, galactic_lb, galactocentric_pc, merge, reconcile,
                                reconcile_gaia_colour, share_companion_distances, temperature_of_bv)
from galactic.stars import (
    RealStar, lifetime_gyr, progenitor_lifetime_gyr, real_stars, sector_stars, sectors_by_distance, star_by_key,
    sun_position_pc,
)


@pytest.mark.parametrize("ra, dec, l, b", [
    (101.287155, -16.716116, 227.230, -8.890),   # Sirius
    (88.792939, 7.407064, 199.787, -8.959),      # Betelgeuse
    (219.902066, -60.833975, 315.731, -0.680),   # Alpha Centauri A
    (266.416837, -29.007810, 359.944, -0.046),   # Sgr A*
    (266.404996, -28.936172, 0.000, 0.000),      # the Galactic Centre by definition
])
def test_known_stars_land_at_their_galactic_coordinates(ra, dec, l, b):
    got_l, got_b = galactic_lb(ra, dec)
    assert abs((got_l - l + 180) % 360 - 180) < 0.01 and abs(got_b - b) < 0.01


def test_north_galactic_pole():
    assert galactic_lb(192.85948, 27.12825)[1] == pytest.approx(90, abs=1e-4)


def test_frame_puts_the_centre_inward_and_rotation_towards_minus_y():
    sx, sy, sz = sun_position_pc(MILKY_WAY)
    towards_centre = galactocentric_pc(0, 0, 1000)
    towards_rotation = galactocentric_pc(90, 0, 1000)
    assert towards_centre[0] == pytest.approx(sx - 1000)
    assert towards_rotation[1] == pytest.approx(-1000) and towards_rotation[0] == pytest.approx(sx)
    assert galactocentric_pc(0, 90, 50)[2] == pytest.approx(sz + 50)
    assert math.dist(galactocentric_pc(123, -45, 0), (sx, sy, sz)) == pytest.approx(0)


def test_named_stars_take_their_published_ages_and_companions_share_them():
    by_name = {star.display_name: star for star in real_stars()}
    for name, age, source in (("Fomalhaut", 0.44, "Mamajek 2012"), ("Vega", 0.70, "Monnier et al. 2012"),
                              ("Sirius", 0.242, "Bond et al. 2017"), ("Altair", 0.088, "Rieutord et al. 2024")):
        assert by_name[name].age_gyr == pytest.approx(age) and dict(by_name[name].provenance)["age_gyr"] == source
    sirius_b, proxima = by_name["GJ 244"], by_name["Proxima Centauri"]
    assert sirius_b.white_dwarf and sirius_b.age_gyr == by_name["Sirius"].age_gyr
    assert proxima.age_gyr == by_name["Rigil Kentaurus"].age_gyr == by_name["Toliman"].age_gyr == pytest.approx(5.3)


def test_white_and_brown_dwarfs_are_not_built_as_massive_stars():
    sun = sun_position_pc(MILKY_WAY)
    census = [star for star in real_stars() if star.distance_pc(sun) <= 25.5]
    for star in census:
        if star.white_dwarf:
            assert star.mass_solar < 1.4
            youngest = progenitor_lifetime_gyr(star.mass_solar)
            if "age_gyr" in star.estimated and youngest is not None:  # measured ages win over the floor
                assert star.age_gyr >= min(youngest, MILKY_WAY.disk_age_gyr)
        if star.spectral_type[:1] in ("O", "B"):
            assert star.luminosity_solar_value > 10  # hot labels only on luminous stars
    luhman_16 = next(star for star in census if star.display_name == "GJ 11551")
    assert luhman_16.spectral_type.startswith("L") and luhman_16.mass_solar < 0.08
    assert luhman_16.star().radius_km == pytest.approx(0.1 * 695_700, rel=0.01)
    assert dict(star_by_key("Toliman").provenance).get("luminosity_solar") != "Gaia FLAME"


def test_a_hot_gaia_label_on_a_red_star_gives_way_to_its_colour():
    sequence = [{"SpT": "B5V", "Teff": 15700.0, "Bp-Rp": -0.15}, {"SpT": "G2V", "Teff": 5770.0, "Bp-Rp": 0.82},
                {"SpT": "M0.5V", "Teff": 3800.0, "Bp-Rp": 1.9}]
    red = RealStarRow(name="red", spectral_type="B", spectral_type_src="Gaia ESP-HS", color_bp_rp=2.0)
    notes: list[str] = []
    reconcile_gaia_colour(red, sequence, notes)
    assert (red.spectral_type, red.temperature_k) == ("M0.5V", 3800.0) and notes[0].endswith("replaced")
    blue = RealStarRow(name="blue", spectral_type="B", spectral_type_src="Gaia ESP-HS", color_bp_rp=-0.1)
    reconcile_gaia_colour(blue, sequence, notes)
    assert blue.spectral_type == "B" and len(notes) == 1


def test_a_white_dwarf_is_no_younger_than_its_progenitor():
    assert progenitor_lifetime_gyr(1.018) == pytest.approx(lifetime_gyr((1.018 + 0.06 - 0.471) / 0.107))  # Sirius B
    assert progenitor_lifetime_gyr(0.45) is None  # lighter than any single-star remnant


def _planet(name, host, gaia="", hip="", letter="b"):
    return {"pl_name": name, "pl_letter": letter, "hostname": host, "hip_name": hip, "hd_name": "",
            "gaia_dr3_id": gaia, "sy_snum": "1", "sy_pnum": "1", "sy_dist": "10.0", "st_teff": "5000",
            "st_met": "0.1", "st_age": "4", "st_mass": "0.9", "st_rad": "0.9", "st_lum": "-0.2",
            "st_spectype": "K1 V", "pl_bmasse": "300", "pl_bmassprov": "Msini", "pl_rade": "", "pl_orbsmax": "1",
            "pl_orbper": "365", "pl_orbeccen": "0.1", "pl_orbincl": "", "discoverymethod": "Radial Velocity",
            "disc_year": "2000", "ra": "10", "dec": "20"}


def _census(cns5_id, gaia="", hip="", plx="100"):
    return {"cns5_id": cns5_id, "gj_id": "", "component_id": "", "n_components": "1", "primary_flag": "t",
            "gj_system_primary": "", "gaia_edr3_id": gaia, "hip_id": hip, "ra": "10", "dec": "20", "parallax": plx,
            "parallax_error": "0.1", "g_mag": "8", "bp_mag": "", "rp_mag": "", "j_mag": "", "k_mag": "", "w1_mag": ""}


def test_one_star_in_every_source_becomes_one_row():
    names = [{"proper names": "Testa", "Designation": "HR 1", "HIP": "123", "RA": "10", "DEC": "20"}]
    planets = [_planet("Host b", "Host", gaia="Gaia DR3 999999"), _planet("Host c", "Host", gaia="Gaia DR3 999999", letter="c")]
    census = [_census("1", gaia="999999", hip="123"), _census("2"), _census("3")]
    gaia = {999999: {"ra": "10", "dec": "20", "parallax": "100", "parallax_over_error": "500", "teff_gspspec": "",
                     "teff_gspphot": "5100", "mh_gspspec": "", "mh_gspphot": "", "age_flame": "", "mass_flame": "",
                     "radius_flame": "", "lum_flame": "", "spectraltype_esphs": "K"}}
    stars, planet_rows, notes = merge(names, planets, census, gaia, {}, {123: 999999})
    named = [s for s in stars if s.iau_name]
    assert len(named) == 1 and named[0].code == "HIP 123" and named[0].host_name == "Host" and named[0].planets == 2
    assert named[0].distance_src == "Gaia DR3" and named[0].distance_pc == pytest.approx(10)
    assert named[0].temperature_src == "Gaia GSP-Phot" and named[0].spectral_type == "K1 V"
    assert {p["host_code"] for p in planet_rows} == {"HIP 123"}
    assert sorted(s.code for s in stars if not s.iau_name) == ["CNS5 2", "CNS5 3"]  # ID-less objects stay apart
    assert not notes


def test_stars_without_a_distance_are_skipped_and_reported():
    names = [{"proper names": "Farflung", "Designation": "HR 2", "HIP": "", "RA": "1", "DEC": "2"}]
    stars, _, notes = merge(names, [], [], {}, {}, {})
    assert stars == [] and notes == ["Farflung: no usable distance or position; skipped"]


def test_a_distant_supergiant_keeps_a_flagged_low_precision_distance():
    names = [{"proper names": "Betelgeuse", "Designation": "HR 2061", "HIP": "27989", "RA": "88.79", "DEC": "7.41"}]
    hipparcos = {27989: {"ra": "88.79", "dec": "7.41", "plx": "6.55", "e_plx": "0.83", "hd": "39801", "sptype": "M1-2Ia-Ibe"}}
    stars, _, notes = merge(names, [], [], {}, hipparcos, {})
    (star,) = stars
    assert star.distance_src == "Hipparcos (low precision)" and star.distance_pc == pytest.approx(152.7, abs=0.1)
    assert star.distance_error_pc == pytest.approx(19.3, abs=0.1) and star.spectral_type == "M1-2Ia-Ibe" and not notes


def test_two_iau_names_on_one_catalogue_star_stay_two_rows():
    names = [{"proper names": "Meissa", "Designation": "HR 1879", "HIP": "26207", "RA": "83.78", "DEC": "9.93"},
             {"proper names": "Heka", "Designation": "HR 1880", "HIP": "", "RA": "83.78", "DEC": "9.93"}]
    hipparcos = {26207: {"ra": "83.78", "dec": "9.93", "plx": "2.96", "e_plx": "0.86", "hd": "36861", "sptype": "O8III"}}
    stars, _, _ = merge(names, [], [], {}, hipparcos, {}, positional={"Heka": (26207, None)})
    assert sorted((s.code, s.name) for s in stars) == [("HIP 26207", "Meissa"), ("HIP 26207 B", "Heka")]


def test_colour_temperature_matches_the_sun():
    assert temperature_of_bv(0.65) == pytest.approx(5800, rel=0.03)


@pytest.mark.parametrize("star, kept_type, kept_temperature, reported", [
    # Capella: a composite 'M1' entry against a G-giant colour; the type goes
    (RealStarRow(name="Capella", spectral_type="M1: comp", spectral_type_src="Hipparcos", color_bv=0.795), "", None, True),
    # Enduri Senggu: an F subgiant given 3371 K by Gaia GSP-Phot; the temperature goes
    (RealStarRow(name="Enduri Senggu", spectral_type="F1IV", color_bv=0.393, temperature_k=3371.0,
                 temperature_src="Gaia GSP-Phot"), "F1IV", None, True),
    # a consistent K dwarf keeps everything
    (RealStarRow(name="Ran", spectral_type="K2 V", color_bv=0.881, temperature_k=5002.0,
                 temperature_src="Gaia GSP-Spec"), "K2 V", 5002.0, False),
    # Aljanah: a K0 giant given 3269 K, an M-dwarf temperature; one class off by letter, 1.3 on the scale
    (RealStarRow(name="Aljanah", spectral_type="K0III", color_bv=1.021, temperature_k=3269.0,
                 temperature_src="Gaia GSP-Phot"), "K0III", None, True),
    # Menkib: an O star whose reddened B−V reads like an A star; the colour is not trusted that blue
    (RealStarRow(name="Menkib", spectral_type="O7.5Iab:", color_bv=0.016), "O7.5Iab:", None, False),
    # Rastaban: a G2 bright giant, redder than a G2 dwarf; giants get 1.5 classes towards the red
    (RealStarRow(name="Rastaban", spectral_type="G2II", color_bv=0.954), "G2II", None, False),
    # Sadalbari: a G8 giant catalogued as M2III; a type cooler than its colour gets no giant allowance
    (RealStarRow(name="Sadalbari", spectral_type="M2III", color_bv=0.933), "", None, True),
    # Mira: a long-period variable; one-epoch colours say little
    (RealStarRow(name="Mira", spectral_type="M5e-M9e", color_bv=0.966), "M5e-M9e", None, False),
])
def test_contradicting_values_are_dropped_and_reported(star, kept_type, kept_temperature, reported):
    notes = []
    reconcile(star, notes)
    assert (star.spectral_type, star.temperature_k) == (kept_type, kept_temperature)
    assert bool(notes) == reported


def test_binary_components_share_the_more_precise_distance():
    a = RealStarRow(name="Rigil Kentaurus", code="HIP 71683", ra_deg=219.902, dec_deg=-60.834, distance_pc=1.3248,
                    distance_src="CNS5", distance_error_pc=0.0072)
    b = RealStarRow(name="Toliman", code="HIP 71681", ra_deg=219.896, dec_deg=-60.838, distance_pc=1.2548,
                    distance_src="Hipparcos", distance_error_pc=0.0408)
    far = RealStarRow(name="Elsewhere", code="HIP 1", ra_deg=219.9, dec_deg=-60.0, distance_pc=1.26,
                      distance_src="Gaia DR3", distance_error_pc=0.0001)
    notes = []
    share_companion_distances([a, b, far], notes)
    assert b.distance_pc == a.distance_pc and b.distance_src == "CNS5 (companion HIP 71683)"
    assert a.distance_pc == 1.3248 and far.distance_pc == 1.26 and len(notes) == 1


def test_companions_that_disagree_keep_their_own_distances():
    sirius_a = RealStarRow(name="Sirius", code="HIP 32349", ra_deg=101.2872, dec_deg=-16.7161, distance_pc=2.6370,
                           distance_src="Hipparcos", distance_error_pc=0.011)
    sirius_b = RealStarRow(name="Sirius B", code="Gaia DR3 1", ra_deg=101.2885, dec_deg=-16.7180, distance_pc=2.6703,
                           distance_src="Gaia DR3", distance_error_pc=0.0016)
    notes = []
    share_companion_distances([sirius_a, sirius_b], notes)
    assert (sirius_a.distance_pc, sirius_b.distance_pc, notes) == (2.6370, 2.6703, [])


def test_catalog_stars_replace_the_procedural_solar_neighbourhood():
    sun = sun_position_pc()
    actual = [
        star
        for _, sector in sectors_by_distance(sun, 25)
        for star in sector_stars(sector)
        if star.distance_pc(sun) <= 25
    ]
    families = real_families()
    expected = [star for star in real_stars() if star.distance_pc(sun) <= 25
                and (star.code not in families or families[star.code].primary.code == star.code)]
    assert len(actual) == len(expected) > 5_000
    assert all(isinstance(star, RealStar) for star in actual)
    assert {star.code for star in actual} == {star.code for star in expected}


def test_real_star_aliases_resolve_to_the_permanent_code():
    by_code = star_by_key("HIP 70890")
    assert isinstance(by_code, RealStar)
    assert by_code.display_name == "Proxima Centauri"
    assert all(star_by_key(alias) == by_code for alias in ("Proxima Centauri", "GJ 551", "Proxima Cen"))


def test_known_planets_keep_catalog_values_and_generated_fill_ins_keep_hill_clearance():
    proxima = star_by_key("Proxima Centauri")
    assert isinstance(proxima, RealStar)
    system = generate_system_for(proxima)
    known = {planet.name: planet for planet in system.planets if planet.source == "catalog"}
    assert set(known) == {"Proxima Cen b", "Proxima Cen d"}
    assert known["Proxima Cen b"].heliocentric_distance_au == pytest.approx(0.04848)
    assert known["Proxima Cen b"].orbit.period_days == pytest.approx(11.18465)
    assert known["Proxima Cen b"].radius_km == pytest.approx(1.02 * 6371)
    assert known["Proxima Cen b"].mass_kg >= 1.055 * M_EARTH
    assert "mass_kg (M sin i / sin i)" in known["Proxima Cen b"].estimated
    assert [star.component for star in system.stars] == ["A", "B", "C"]
    proxima_star = system.stars[2]
    assert dict(proxima_star.catalog_ids)["HIP"] == "70890"
    assert all(body.host == "C" and body.id == f"C/known/{body.name}" for body in known.values())
    assert [(pair.label, pair.semi_major_axis_au) for pair in system.pairs] == [("(AB)C", 8700), ("AB", 23.30)]
    catalog = list(known.values())
    fill_ins = [planet for planet in system.planets
                if planet.source == "procgen" and planet.belt is None and planet.host == "C"]
    assert fill_ins == sorted(fill_ins, key=lambda planet: planet.heliocentric_distance_au)
    fill_in_letters = [planet.name.rsplit(" ", 1)[-1] for planet in fill_ins]
    assert all(len(letter) == 1 and letter.islower() for letter in fill_in_letters)
    assert set(fill_in_letters).isdisjoint({"b", "d"})
    assert len({planet.name for planet in system.planets}) == len(system.planets)
    for fill_in in fill_ins:
        for planet in catalog:
            mean_axis = (fill_in.heliocentric_distance_au + planet.heliocentric_distance_au) / 2
            mutual_hill = mean_axis * (
                (fill_in.mass_kg + planet.mass_kg) / (3 * proxima_star.mass_kg)
            ) ** (1 / 3)
            assert abs(fill_in.heliocentric_distance_au - planet.heliocentric_distance_au) >= 10 * mutual_hill


def test_real_star_fill_ins_use_the_normal_planet_names():
    gj_820 = star_by_key("HIP 104214")
    assert isinstance(gj_820, RealStar) and not gj_820.known_planets
    system = generate_system_for(gj_820)
    for star in system.stars:
        fill_ins = [planet for planet in system.planets
                    if planet.source == "procgen" and planet.belt is None and planet.host == star.component]
        assert [planet.name.rsplit(" ", 1)[-1] for planet in fill_ins] == list(
            "bcdefghijklmnopqrstuvwxyz"[:len(fill_ins)])


def test_binary_components_that_share_a_catalog_name_get_their_component_letters():
    first, second = star_by_key("HIP 104214"), star_by_key("HIP 104217")
    assert (first.display_name, second.display_name) == ("GJ 820 A", "GJ 820 B")
    system = generate_system_for(first)
    assert system == generate_system_for(second)
    assert [star.name for star in system.stars] == ["GJ 820 A", "GJ 820 B"]
    assert system.pairs[0].source == "projected CNS5 separation"
    assert star_by_key("GJ 820 B") == second


def test_ltt1445_planets_stay_with_their_observed_host():
    record = star_by_key("HIP 14101")
    system = generate_system_for(record)
    assert len(system.stars) == 3
    planets = {planet.name: planet for planet in system.planets if planet.source == "catalog"}
    assert set(planets) == {planet.name for planet in record.known_planets}
    assert planets and all(planet.host == "A" for planet in planets.values())


def test_catalog_giants_and_white_dwarfs_keep_unusual_stellar_properties():
    giant = star_by_key("Betelgeuse")
    white_dwarf = next(star for star in real_stars() if star.white_dwarf)
    assert isinstance(giant, RealStar) and giant.giant
    assert giant.star().radius_km > 2 * 695_700
    assert white_dwarf.star().spectral_class == "D"
    assert white_dwarf.star().radius_km < 0.1 * 695_700
    giant_system = generate_system_for(giant)
    surface_au = 1.2 * giant_system.primary.radius_km / AU_KM
    assert all(
        planet.source == "catalog"
        or planet.heliocentric_distance_au * (1 - planet.orbit.eccentricity) > surface_au
        for planet in giant_system.planets
    )
