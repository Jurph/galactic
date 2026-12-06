import pytest

from galactic.surface import derive_giant_structure


JUPITER = dict(type_code="GG", mass_kg=1.898e27, radius_km=69_911.0, surface_gravity_m_s2=24.79, effective_temperature_k=124.0)
SATURN = dict(type_code="GG", mass_kg=5.683e26, radius_km=58_232.0, surface_gravity_m_s2=10.44, effective_temperature_k=95.0)
URANUS = dict(type_code="IG", mass_kg=8.681e25, radius_km=25_362.0, surface_gravity_m_s2=8.69, effective_temperature_k=59.0)
NEPTUNE = dict(type_code="IG", mass_kg=1.024e26, radius_km=24_622.0, surface_gravity_m_s2=11.15, effective_temperature_k=59.0)


def test_giant_structure_is_deterministic_and_plausible():
    jupiter = derive_giant_structure(**JUPITER)
    assert derive_giant_structure(**JUPITER) == jupiter
    assert 0.1 < jupiter.transition_depth_km / JUPITER["radius_km"] < 0.3
    assert 0.7 < 1 - jupiter.transition_depth_km / JUPITER["radius_km"] < 0.95
    saturn = derive_giant_structure(**SATURN)
    assert 0.35 < 1 - saturn.transition_depth_km / SATURN["radius_km"] < 0.9
    assert jupiter.envelope_transition == saturn.envelope_transition == "metallic_hydrogen"


def test_ice_giants_have_ionic_envelopes_and_compact_cores():
    for inputs in (URANUS, NEPTUNE):
        structure = derive_giant_structure(**inputs)
        assert structure.envelope_transition == "ionic_ocean"
        assert 0.1 < structure.transition_depth_km / inputs["radius_km"] < 0.3
        assert 0.15 < structure.core_radius_km / inputs["radius_km"] < 0.35


def test_structure_rejects_nonphysical_inputs():
    with pytest.raises(ValueError):
        derive_giant_structure(**{**JUPITER, "mass_kg": 0})
