"""Units and the audit trail.

Every number the engine produces should be a Traced value: a pint quantity plus the
equation or source it came from. The report reads `source` to make each figure
checkable ("Every number checkable" in the done-means list).
"""

from __future__ import annotations

from dataclasses import dataclass

import pint

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity


@dataclass(frozen=True)
class Traced:
    value: pint.Quantity
    source: str  # equation id, correlation + cost year, or citation
    note: str = ""

    def to(self, unit: str) -> Traced:
        return Traced(self.value.to(unit), self.source, self.note)

    def __str__(self) -> str:
        return f"{self.value:~P}  [{self.source}]"
