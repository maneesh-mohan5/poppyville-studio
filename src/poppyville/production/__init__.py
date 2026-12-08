"""Local, free production engine: procedural audio, Kokoro voices, HyperFrames composition, assembly and QC."""
from .run import BLOCKED, READY, TECH, produce

__all__ = ["produce", "READY", "TECH", "BLOCKED"]
