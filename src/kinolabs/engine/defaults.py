"""Engine inputs: what the procedure stated, plus documented defaults for what it didn't.

Every value the engine uses is a Traced with a source. Values we have not yet sourced
are marked PLACEHOLDER so they show up in the report and get replaced during
validation (Tue 15 Dec) rather than hiding inside the code.
"""

from __future__ import annotations

from kinolabs.spec import ProcessSpec
from kinolabs.units import Q_, Traced

PLACEHOLDER = "PLACEHOLDER: confirm against CHEE3006 design"
FROM_PROCEDURE = "stated in the procedure"
BIOSTEAM = "BioSTEAM default"


class EngineInputError(ValueError):
    """The procedure is missing something the engine cannot sensibly assume."""


#: Used only when the procedure doesn't state the value.
SPEC_DEFAULTS: dict[str, Traced] = {
    "fermentation_T": Traced(Q_(32.0, "degC"), BIOSTEAM + " (Fermentation unit, 305.15 K)"),
    "fermentation_time": Traced(Q_(24.0, "h"), PLACEHOLDER),
    "sugar_conversion": Traced(Q_(0.95, ""), PLACEHOLDER),
    "ethanol_yield_of_theoretical": Traced(Q_(0.90, ""), PLACEHOLDER),
    "ethanol_purity": Traced(Q_(0.995, ""), PLACEHOLDER + " (fuel-grade target)"),
    "operating_hours": Traced(Q_(8000.0, "h/yr"), PLACEHOLDER),
}

#: Engine design choices that no lab procedure would state.
DESIGN_DEFAULTS: dict[str, Traced] = {
    # Fermentation by-products: share of the non-ethanol sugar that becomes cell mass;
    # the rest is lumped as glycerol.
    "byproduct_to_biomass": Traced(Q_(0.5, ""), PLACEHOLDER),
    # CO2 scrubber wash water, kg per kg of fermenter vent gas.
    "scrubber_water_per_vent": Traced(Q_(1.0, ""), PLACEHOLDER),
    # Beer column: ethanol mole fraction in the distillate vapour and the bottoms.
    "beer_column_y_top": Traced(Q_(0.25, ""), PLACEHOLDER + " (~46 wt% ethanol)"),
    "beer_column_x_bot": Traced(Q_(1e-4, ""), PLACEHOLDER),
    # Rectifier: kept below the 0.894 azeotrope; the sieve does the rest.
    "rectifier_y_top": Traced(Q_(0.82, ""), PLACEHOLDER + " (~92 wt% ethanol)"),
    "rectifier_x_bot": Traced(Q_(1e-4, ""), PLACEHOLDER),
    # Reflux ratio as a multiple of the minimum.
    "reflux_ratio_factor": Traced(Q_(1.25, ""), PLACEHOLDER),
    # Molecular sieve: fraction of ethanol leaving with the product (rest regenerates).
    "sieve_ethanol_recovery": Traced(
        Q_(0.925, ""), "BioSTEAM MolecularSieve documented example split"
    ),
    # Stillage centrifuge.
    "centrifuge_biomass_recovery": Traced(Q_(0.95, ""), PLACEHOLDER),
    "centrifuge_cake_moisture": Traced(Q_(0.40, ""), BIOSTEAM + " (SolidsCentrifuge)"),
}


def _stated(value: float | None, unit: str) -> Traced | None:
    return None if value is None else Traced(Q_(value, unit), FROM_PROCEDURE)


def resolve_inputs(spec: ProcessSpec) -> dict[str, Traced]:
    """Every input the flowsheet needs, each with where it came from."""
    f, s = spec.fermentation, spec.scale
    missing = []
    if spec.feedstock.sugar_wt_frac is None:
        missing.append("feedstock.sugar_wt_frac")
    if s.ethanol_t_per_yr is None:
        missing.append("scale.ethanol_t_per_yr")
    if missing:
        raise EngineInputError(f"The procedure must state: {', '.join(missing)}")

    stated = {
        "sugar_wt_frac": _stated(spec.feedstock.sugar_wt_frac, ""),
        "ethanol_output": _stated(s.ethanol_t_per_yr, "t/yr"),
        "fermentation_T": _stated(f.temperature_C, "degC"),
        "fermentation_time": _stated(f.duration_h, "h"),
        "sugar_conversion": _stated(f.sugar_conversion_frac, ""),
        "ethanol_yield_of_theoretical": _stated(f.ethanol_yield_frac_of_theoretical, ""),
        "ethanol_purity": _stated(spec.product.ethanol_purity_wt_frac, ""),
        "operating_hours": _stated(s.operating_h_per_yr, "h/yr"),
    }
    resolved = {k: v if v is not None else SPEC_DEFAULTS[k] for k, v in stated.items()}
    return resolved | DESIGN_DEFAULTS
