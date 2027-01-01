"""The rules. Importing a module registers its rules with the engine."""
import importlib

from ..core import engine

MODULES = ("layout", "behaviour", "restricted", "config", "inputs")


def load():
    for name in MODULES:
        importlib.import_module("." + name, __name__)
    return engine.REGISTRY
