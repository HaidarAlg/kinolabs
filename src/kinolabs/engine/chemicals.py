"""Chemicals for the sugar-to-ethanol flowsheet.

Sugars and biomass are locked to a condensed phase so they never enter the vapour
in the columns. Properties come from the `chemicals` database via thermosteam,
except Yeast, which is a lumped biomass pseudo-component.
"""

from __future__ import annotations

from functools import cache

import thermosteam as tmo

#: Typical elemental composition of microbial biomass, C-mol basis
#: (Doran, Bioprocess Engineering Principles, standard biomass formula).
BIOMASS_FORMULA = "CH1.8O0.5N0.2"


@cache
def create_chemicals() -> tmo.CompiledChemicals:
    chemicals = tmo.Chemicals(
        [
            tmo.Chemical("Water"),
            tmo.Chemical("Ethanol"),
            tmo.Chemical("Glucose", phase="l"),
            tmo.Chemical("Sucrose", phase="l"),
            tmo.Chemical("Glycerol"),
            tmo.Chemical("CO2", phase="g"),
            tmo.Chemical("O2", phase="g"),
            tmo.Chemical("NH3", phase="g"),
            tmo.Chemical(
                "Yeast", search_db=False, phase="s", formula=BIOMASS_FORMULA, default=True
            ),
        ]
    )
    chemicals.compile()
    return chemicals
