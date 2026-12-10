"""Fri 11 Dec: flowsheet and mass balance."""

from pathlib import Path

import pytest

from kinolabs.engine.balance import MASS_TOLERANCE, check_mass_balance
from kinolabs.engine.defaults import FROM_PROCEDURE, PLACEHOLDER, EngineInputError
from kinolabs.engine.flowsheet import build_flowsheet
from kinolabs.spec import ProcessSpec

EXAMPLE = Path(__file__).parents[1] / "examples" / "procedures" / "expected_spec.json"


def example_spec(**changes) -> ProcessSpec:
    data = ProcessSpec.model_validate_json(EXAMPLE.read_text()).model_dump()
    for path, value in changes.items():
        section, field = path.split("__")
        data[section][field] = value
    return ProcessSpec.model_validate(data)


@pytest.fixture(scope="module")
def plant():
    return build_flowsheet(example_spec())


def test_hits_target_output(plant):
    hours = plant.inputs["operating_hours"].value.to("h/yr").magnitude
    t_per_yr = plant.ethanol.imass["Ethanol"] * hours / 1000
    assert t_per_yr == pytest.approx(50_000, rel=1e-5)


def test_meets_product_purity(plant):
    e = plant.ethanol
    assert e.imass["Ethanol"] / e.F_mass == pytest.approx(0.995, abs=1e-6)


def test_mass_balance_closes(plant):
    report = check_mass_balance(plant)
    assert report.closes(MASS_TOLERANCE), report.failures()


def test_elements_close(plant):
    report = check_mass_balance(plant)
    assert set(report.elements) == {"C", "H", "O", "N"}
    assert max(report.elements.values()) < MASS_TOLERANCE


def test_all_flows_non_negative(plant):
    for stream in [*plant.system.feeds, *plant.system.products]:
        assert (stream.mol >= 0).all(), stream.ID


def test_no_ammonia_reaches_the_columns(plant):
    beer_column_feed = plant.units["D101"].ins[0]
    assert beer_column_feed.imol["NH3"] < 1e-9


def test_same_spec_same_plant():
    spec = example_spec()
    assert build_flowsheet(spec).stream_table() == build_flowsheet(spec).stream_table()


def test_glucose_feed_also_balances():
    plant = build_flowsheet(example_spec(feedstock__name="glucose syrup"))
    assert plant.feeds["juice"].imass["Glucose"] > 0
    assert check_mass_balance(plant).closes()


def test_every_input_has_a_source(plant):
    assert all(t.source for t in plant.inputs.values())
    assert plant.inputs["sugar_conversion"].source == FROM_PROCEDURE


def test_unstated_values_fall_back_to_labelled_defaults():
    plant = build_flowsheet(example_spec(fermentation__sugar_conversion_frac=None))
    assert plant.inputs["sugar_conversion"].source.startswith(PLACEHOLDER)
    assert check_mass_balance(plant).closes()


def test_unsupported_feedstock_is_refused():
    with pytest.raises(EngineInputError, match="not supported"):
        build_flowsheet(example_spec(feedstock__name="corn mash"))


def test_missing_scale_is_refused():
    with pytest.raises(EngineInputError, match="ethanol_t_per_yr"):
        build_flowsheet(example_spec(scale__ethanol_t_per_yr=None))
