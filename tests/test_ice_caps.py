from galactic.climate import derive_climate
from galactic.model import Atmosphere, Composition


def composition(water: float) -> Composition:
    return Composition(iron=0.3, ice=0.0, water_coverage=water, carbon=0.0, organic_haze=0.0, sulfur=0.0, has_methane=False)


def climate(*, water: float, pressure: float, atmosphere_kind: str, tilt: float = 25.0, locked: bool = False, equilibrium: float = 255.0):
    atmosphere = Atmosphere(atmosphere_kind, pressure, 44.0 if atmosphere_kind.startswith("CO2") else 29.0, 8.0, 50.0)
    return derive_climate(equilibrium, atmosphere, composition(water), locked_to_star=locked, axial_tilt_deg=tilt, solid_surface=True)


def test_earth_inventory_keeps_polar_ice_caps():
    earth = climate(water=0.71, pressure=1.0, atmosphere_kind="N2_O2", equilibrium=255.0)
    assert 0.10 < earth.ice_cover_fraction < 0.20
    assert earth.ice_line_k is not None


def test_mars_inventory_is_small_and_below_freezing_line():
    mars = climate(water=0.017, pressure=0.006, atmosphere_kind="CO2_THIN", equilibrium=210.0)
    assert 0.005 < mars.ice_cover_fraction <= 0.017
    assert mars.ice_line_k is not None and mars.ice_line_k < 273.15


def test_high_obliquity_puts_coldest_ice_at_equator():
    high = climate(water=0.017, pressure=10.0, atmosphere_kind="N2_O2", tilt=70.0, equilibrium=255.0)
    assert high.profile_k[0] < high.profile_k[-1]


def test_star_locked_ice_is_on_night_side():
    locked = climate(water=0.017, pressure=1.0, atmosphere_kind="N2_O2", locked=True, equilibrium=255.0)
    assert locked.profile_k[-1] < locked.profile_k[0]
    assert locked.ice_line_k is not None
