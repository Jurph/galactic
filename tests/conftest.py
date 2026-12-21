import pytest

from galactic.catalog import load_catalog


@pytest.fixture(scope="session")
def catalog():
    return load_catalog(names={"Sol System"})


@pytest.fixture(scope="session")
def sol(catalog):
    return catalog[0]
