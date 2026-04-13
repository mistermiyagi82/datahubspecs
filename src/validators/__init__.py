"""Validators for all phases of the DataPraat validation framework."""

# Import all validator modules to trigger auto-registration
from . import phase1, phase2, phase3, phase4, phase5, phase6, phase7

__all__ = ["phase1", "phase2", "phase3", "phase4", "phase5", "phase6", "phase7"]
