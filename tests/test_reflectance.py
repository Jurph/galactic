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
