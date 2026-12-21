import pytest

from galactic.catalog import load_catalog


@pytest.mark.slow
def test_filtered_sol_matches_full_catalog():
    full = next(system for system in load_catalog() if system.name == "Sol System")
    filtered = load_catalog(names={"Sol System"})
    assert filtered == (full,)
