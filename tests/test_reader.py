from pathlib import Path
from types import SimpleNamespace

import pytest

from kinolabs.reader import ReaderError, read_procedure
from kinolabs.spec import ProcessSpec

EXAMPLES = Path(__file__).parents[1] / "examples" / "procedures"
WORDINGS = sorted(EXAMPLES.glob("sugarcane_v*.txt"))


class FakeClient:
    """Stands in for anthropic.Anthropic so these tests run offline in CI."""

    def __init__(self, response):
        self.beta = SimpleNamespace(messages=SimpleNamespace(parse=lambda **kw: response))


def _expected() -> ProcessSpec:
    return ProcessSpec.model_validate_json((EXAMPLES / "expected_spec.json").read_text())


def test_returns_parsed_spec():
    response = SimpleNamespace(stop_reason="end_turn", stop_details=None, parsed_output=_expected())
    assert read_procedure("...", client=FakeClient(response)) == _expected()


def test_refusal_raises():
    response = SimpleNamespace(stop_reason="refusal", stop_details={"category": "bio"}, parsed_output=None)
    with pytest.raises(ReaderError):
        read_procedure("...", client=FakeClient(response))


@pytest.mark.live
def test_three_wordings_give_the_same_spec():
    """Thu 10 Dec done-when. Calls the API: uv run pytest -m live"""
    assert len(WORDINGS) == 3
    specs = [read_procedure(p.read_text(encoding="utf-8")) for p in WORDINGS]
    for spec in specs:
        spec.reader_notes.clear()  # free text; compare the numbers
    assert specs[0] == specs[1] == specs[2]
    assert specs[0].model_dump(exclude={"feedstock": {"name"}}) == _expected().model_dump(
        exclude={"feedstock": {"name"}}
    )
