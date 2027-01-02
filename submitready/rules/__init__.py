"""The rules. Importing a module registers its rules with the engine."""
import importlib

from ..core import engine
from .catalogue import META

engine.CATALOGUE.update(META)

MODULES = ("layout", "manifest", "components", "behaviour", "packages", "disclosure", "restricted", "config", "advisory", "inputs", "runtime")


def load():
    for name in MODULES:
        importlib.import_module("." + name, __name__)
    return engine.REGISTRY
