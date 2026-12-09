"""Fri 11 Dec - Flowsheet and mass balance. Owner: Haidar.

Unit library assembled from the spec: fermenter, CO2 scrubber, beer column,
rectifier, molecular-sieve dryer, stillage separation (BioSTEAM units).

Done when: overall and per-component balances close within 0.1%.
"""

from __future__ import annotations

from kinolabs.spec import ProcessSpec


def build_flowsheet(spec: ProcessSpec):
    """Return a solved BioSTEAM system for the spec."""
    raise NotImplementedError("Fri 11 Dec")
