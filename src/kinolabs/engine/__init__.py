"""Deterministic engine: same spec in, same plant out. No AI below this line.

chemicals.py  - chemical set (BioSTEAM / thermosteam)
defaults.py   - every input with its source; PLACEHOLDER marks what still needs sourcing
flowsheet.py  - Fri 11 Dec: unit library + mass balance   (closes within 0.1%)
balance.py    - mass balance checks: overall, elements, per component per unit
energy.py     - Sat 12 Dec: ethanol-water VLE, duties     (closes within 1%, respects azeotrope)
sizing.py     - Sun 13 Dec: equipment sizing              (feeds kinolabs.economics)
"""

from kinolabs.engine.balance import BalanceReport, check_mass_balance
from kinolabs.engine.defaults import EngineInputError
from kinolabs.engine.flowsheet import Plant, build_flowsheet

__all__ = ["BalanceReport", "EngineInputError", "Plant", "build_flowsheet", "check_mass_balance"]
