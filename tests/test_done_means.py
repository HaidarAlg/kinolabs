"""The five tests the prototype must pass (build plan, "Done means").

Each is skipped until its piece lands; un-skip it in the same PR as the code.
"""

import pytest


@pytest.mark.skip(reason="Fri 11 / Sat 12 Dec: engine not built yet")
def test_balances_close():
    """Mass within 0.1%, energy within 1%, for every run."""


@pytest.mark.skip(reason="Sun 13 Dec: needs economics")
def test_same_input_same_answer():
    """One procedure, three wordings, identical CAPEX."""


@pytest.mark.skip(reason="Tue 15 Dec: validation")
def test_close_to_reality():
    """CAPEX and minimum selling price within 30% of CHEE3006 and a published study."""


@pytest.mark.skip(reason="Mon 14 Dec: report")
def test_every_number_checkable():
    """Every figure in the report names its equation or source."""


@pytest.mark.skip(reason="Tue 15 Dec: ChatGPT comparison is recorded, not unit-tested")
def test_beats_the_chatbot():
    """ChatGPT's three runs: CAPEX spread and whether its balances close, against ours."""
