"""Contracts for mineral surfaces: star-weighted albedo and colour from measured spectra."""

from galactic import reflectance


def test_a_perfect_white_reflector_is_srgb_white_and_black_is_black():
    n = len(reflectance.spectrum("basaltic"))
    assert all(abs(c - 1) < 0.01 for c in reflectance.colour((1.0,) * n))
    assert reflectance.colour((0.0,) * n) == (0.0, 0.0, 0.0)


def test_oxidised_iron_reads_red_and_sulfur_yellow_against_grey_basalt():
    r, g, b = reflectance.surface_colour("fe_oxidized")
    br, bg, bb = reflectance.surface_colour("basaltic")
    assert r - b > br - bb + 0.05
    sr, sg, sb = reflectance.surface_colour("sulfur")
    assert sr > sb + 0.3 and sg > sb + 0.3


def test_red_bright_minerals_reflect_more_of_a_red_star():
    """Hematite is dark in the blue and bright in the red: its surface reflects more of an M dwarf's light than
    the Sun's, while snow-free basalt barely changes."""
    assert reflectance.broadband("fe_oxidized", 3000.0) > reflectance.broadband("fe_oxidized", 5772.0) + 0.02
    assert abs(reflectance.broadband("basaltic", 3000.0) - reflectance.broadband("basaltic", 5772.0)) < 0.02


def test_a_mix_lies_between_its_minerals():
    """Intimate mixing averages single-scattering albedo, so a mixture's reflectance is bracketed by its parts."""
    _, library = reflectance._library()
    mixed = reflectance.spectrum("ultramafic")
    for k, value in enumerate(mixed):
        low, high = sorted((library["olivine"][k], library["enstatite"][k]))
        assert low - 1e-9 <= value <= high + 1e-9


def test_sulfur_takes_the_redox_state_and_marss_soil_sulfur():
    """Mars's catalog sulfur gives its measured soil sulfur (Gellert et al. 2006: 6.61 wt% SO3, 2.64 wt% S),
    as sulfate where the surface is oxidising and sulfide where it is reducing."""
    from galactic.surface import SULFUR_MASS_FRACTION, admixture
    from galactic.model import Composition
    mars = Composition(iron=0.25, ice=0.05, water_coverage=0.0, carbon=0.0, organic_haze=0.0, sulfur=0.1,
                       has_methane=False)
    oxidised = admixture(mars, oxidizing=True, cold=False)
    assert set(oxidised) == {"gypsum"}
    assert abs(oxidised["gypsum"] * SULFUR_MASS_FRACTION["gypsum"] - 0.0264) < 1e-6
    assert set(admixture(mars, oxidizing=False, cold=False)) == {"iron_sulfide"}


def test_carbon_mixed_into_rock_darkens_it():
    plain = reflectance.broadband("basaltic", 5772.0)
    sooty = reflectance.broadband("basaltic", 5772.0, (("carbon_black", 0.1),))
    assert sooty < plain - 0.005


def test_a_big_core_does_not_reach_the_surface_but_a_bare_core_fragment_does():
    """Mercury has the largest core and only 1-2 wt% surface iron (Weider et al. 2014): bulk iron leaves no
    metal on the ground; a captured core fragment is all metal."""
    from galactic.model import Composition
    from galactic.surface import cover_materials
    mercury = Composition(iron=0.6, ice=0.0, water_coverage=0.0, carbon=0.0, organic_haze=0.0, sulfur=0.0,
                          has_methane=False)
    kwargs = dict(oxidizing=False, cold=False, molten=False, tidal_heating_io=0.0, liquid_water_gyr=0.0)
    assert cover_materials(mercury, exposed_core=False, **kwargs) == {"basaltic": 1.0}
    assert cover_materials(mercury, exposed_core=True, **kwargs) == {"metal": 1.0}


def test_tholins_coat_before_ice_shows():
    """On a cold body organics lie over the ice: the ice share comes out of what the coat leaves."""
    from galactic.model import Composition
    from galactic.surface import cover_materials
    titan = Composition(iron=0.0, ice=0.5, water_coverage=0.0, carbon=0.1, organic_haze=0.8, sulfur=0.0,
                        has_methane=True)
    areas = cover_materials(titan, oxidizing=False, cold=True, molten=False, tidal_heating_io=0.0,
                            liquid_water_gyr=0.0, exposed_core=False)
    assert abs(areas["tholins"] - 0.82) < 1e-9
    assert abs(areas["water_ice"] - (1 - 0.82) * 0.5 * 0.9 / 0.8) < 1e-9
    assert abs(sum(areas.values()) - 1) < 1e-9
