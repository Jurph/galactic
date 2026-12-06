"""Named, in-place atlas model migrations."""

MIGRATIONS = {}


def register(name):
    def decorate(function):
        MIGRATIONS[name] = function
        return function
    return decorate
