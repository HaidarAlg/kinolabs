import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from kinolabs.spec import ProcessSpec

EXAMPLES = Path(__file__).parents[1] / "examples" / "procedures"


def expected() -> ProcessSpec:
    return ProcessSpec.model_validate_json((EXAMPLES / "expected_spec.json").read_text())


def test_expected_spec_is_valid():
    spec = expected()
    assert spec.fermentation.organism == "Saccharomyces cerevisiae"
    assert spec.scale.ethanol_t_per_yr == 50_000


def test_json_round_trip_is_identical():
    spec = expected()
    assert ProcessSpec.model_validate_json(spec.model_dump_json()) == spec


def test_fraction_out_of_range_is_rejected():
    data = json.loads((EXAMPLES / "expected_spec.json").read_text())
    data["fermentation"]["ethanol_yield_frac_of_theoretical"] = 1.2
    with pytest.raises(ValidationError):
        ProcessSpec.model_validate(data)


def test_unknown_fields_are_rejected():
    data = json.loads((EXAMPLES / "expected_spec.json").read_text())
    data["feedstock"]["price_gbp"] = 10
    with pytest.raises(ValidationError):
        ProcessSpec.model_validate(data)
