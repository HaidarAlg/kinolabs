"""Mass balance checks for a solved plant (done-means test 1, mass half).

Three independent checks, all as relative errors:

- overall:   total mass in vs total mass out of the whole plant;
- elements:  C, H, O and N in vs out of the whole plant, which proves the reactions
             neither create nor destroy matter;
- components: every chemical, around every unit. Non-reacting units must close on
             their own; the fermenter's net generation is what the reactions produced,
             and the elements check above is what makes that trustworthy.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from kinolabs.engine.flowsheet import Fermenter, Plant

MASS_TOLERANCE = 1e-3  # 0.1 %, from the build plan
_NEGLIGIBLE_KG_H = 1e-9


@dataclass
class BalanceReport:
    overall: float
    elements: dict[str, float]
    components_by_unit: dict[str, dict[str, float]]
    components_plant: dict[str, float]

    @property
    def worst(self) -> float:
        unit_worst = [max(v.values(), default=0.0) for v in self.components_by_unit.values()]
        return max(
            [self.overall, *self.elements.values(), *unit_worst, *self.components_plant.values()]
        )

    def closes(self, tolerance: float = MASS_TOLERANCE) -> bool:
        return self.worst <= tolerance

    def failures(self, tolerance: float = MASS_TOLERANCE) -> list[str]:
        out = []
        if self.overall > tolerance:
            out.append(f"overall: {self.overall:.2e}")
        out += [f"element {k}: {v:.2e}" for k, v in self.elements.items() if v > tolerance]
        for unit, errs in self.components_by_unit.items():
            out += [f"{unit} {k}: {v:.2e}" for k, v in errs.items() if v > tolerance]
        out += [f"plant {k}: {v:.2e}" for k, v in self.components_plant.items() if v > tolerance]
        return out


def _rel(a: float, b: float) -> float:
    scale = max(abs(a), abs(b))
    return 0.0 if scale < _NEGLIGIBLE_KG_H else abs(a - b) / scale


def _mass_by_chemical(streams) -> dict[str, float]:
    totals = defaultdict(float)
    for s in streams:
        for chem in s.chemicals:
            totals[chem.ID] += float(s.imass[chem.ID])
    return totals


def _element_flows(streams) -> dict[str, float]:
    """kmol/h of each element."""
    totals = defaultdict(float)
    for s in streams:
        for chem in s.chemicals:
            n = float(s.imol[chem.ID])
            if n:
                for element, count in chem.atoms.items():
                    totals[element] += n * count
    return totals


def check_mass_balance(plant: Plant) -> BalanceReport:
    feeds, products = plant.system.feeds, plant.system.products

    overall = _rel(sum(s.F_mass for s in feeds), sum(s.F_mass for s in products))

    e_in, e_out = _element_flows(feeds), _element_flows(products)
    elements = {e: _rel(e_in[e], e_out[e]) for e in sorted(set(e_in) | set(e_out))}

    by_unit = {}
    generation = defaultdict(float)
    for unit in plant.system.units:
        m_in, m_out = _mass_by_chemical(unit.ins), _mass_by_chemical(unit.outs)
        if isinstance(unit, Fermenter):
            for chem in set(m_in) | set(m_out):
                generation[chem] += m_out[chem] - m_in[chem]
            continue
        by_unit[unit.ID] = {c: _rel(m_in[c], m_out[c]) for c in set(m_in) | set(m_out)}

    p_in, p_out = _mass_by_chemical(feeds), _mass_by_chemical(products)
    plant_components = {
        c: _rel(p_in[c] + generation[c], p_out[c]) for c in set(p_in) | set(p_out) | set(generation)
    }
    return BalanceReport(overall, elements, by_unit, plant_components)
