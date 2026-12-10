"""Fri 11 Dec - Flowsheet and mass balance. Owner: Haidar.

Sugar-to-ethanol plant assembled from the spec (BioSTEAM units):

    juice + nutrient -> M101 -> R101 fermenter -> beer ------------> M102 -> D101 beer column
                                     | vent                          ^          |        | stillage
                                     v                               |          v        v
                     wash water -> S101 CO2 scrubber -> liquor ------+        M103     C101 centrifuge
                                     | CO2 vent                                 |        -> cake, vinasse
                                                                                v
                                         sieve regenerate (recycle) ---------> D102 rectifier -> bottoms
                                                                                | hydrous ethanol
                                                                                v
                                                                              U101 molecular sieve -> ethanol

Done when: overall and per-component balances close within 0.1% (see balance.py).
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import biosteam as bst
import thermosteam as tmo

from kinolabs.engine.chemicals import create_chemicals
from kinolabs.engine.defaults import EngineInputError, resolve_inputs
from kinolabs.spec import ProcessSpec
from kinolabs.units import Traced

#: Stoichiometry. Glycerol formation follows the NREL lignocellulosic ethanol model
#: (Humbird et al. 2011, NREL/TP-5100-47764); cell growth is element-balanced here,
#: with ammonia as the nitrogen source.
SUCROSE_HYDROLYSIS = "Sucrose + Water -> 2Glucose"
ETHANOL_FORMATION = "Glucose -> 2Ethanol + 2CO2"
CELL_GROWTH = "Glucose + 1.2NH3 -> 6Yeast + 2.4Water + 0.3O2"
GLYCEROL_FORMATION = "Glucose + 2Water -> 2Glycerol + O2"
NH3_PER_GLUCOSE_TO_CELLS = 1.2

_BASIS_JUICE_KG_H = 100_000.0  # first guess; rescaled to hit the target output
_ids = itertools.count(1)


class Fermenter(bst.Fermentation):
    """BioSTEAM batch fermentation with an explicit, deterministic vent.

    BioSTEAM's own vent step (Stream.receive_vent) occasionally loses the liquid water
    inside a converging system, so the vent is computed here instead:

    - every non-condensable gas (CO2, O2, NH3) leaves in the vent;
    - the vent leaves saturated with water and ethanol at the fermenter temperature,
      by modified Raoult's law: y_i = gamma_i x_i Psat_i(T) / P.

    Reactions that would need more of a reactant than is present raise an error rather
    than being silently clipped, so a broken balance can't hide.
    """

    GASES = ("CO2", "O2", "NH3")
    VOLATILES = ("Water", "Ethanol")

    #: Applied in order after ethanol formation.
    byproduct_reactions: tuple[tmo.Reaction, ...] = ()

    @staticmethod
    def _react(reaction: tmo.Reaction, stream: tmo.Stream) -> None:
        # Not Reaction.force_reaction: its clean-up of round-off negatives
        # (thermosteam remove_negligible_negative_values) can zero the wrong chemical
        # (it wiped out the water when NH3 ended at -1e-17). Negatives are handled below.
        change = reaction.conversion(stream)
        for i, chem in enumerate(stream.chemicals.IDs):
            if change[i]:
                stream.imol[chem] += change[i]

    def _run(self):
        vent, effluent = self.outs
        effluent.mix_from(self.ins)
        for reaction in (
            self.hydrolysis_reaction,
            self.fermentation_reaction,
            *self.byproduct_reactions,
        ):
            self._react(reaction, effluent)
        for chem in effluent.chemicals.IDs:
            n = effluent.imol[chem]
            if n < -1e-9:
                raise EngineInputError(f"Fermentation needs more {chem} than the feed provides.")
            if n < 0:
                effluent.imol[chem] = 0.0

        vent.empty()
        vent.T = effluent.T = self.T
        vent.P = effluent.P = self.P
        gases = [g for g in self.GASES if g in effluent.chemicals]
        vent.imol[gases] = effluent.imol[gases]
        effluent.imol[gases] = 0.0

        n_gas = vent.F_mol
        if n_gas == 0:
            return
        chems = [effluent.chemicals[i] for i in self.VOLATILES]
        n_liquid = effluent.F_mol
        x = effluent.imol[self.VOLATILES] / n_liquid
        gamma = self.thermo.Gamma(chems)(x / x.sum(), self.T)
        y = gamma * x * [c.Psat(self.T) for c in chems] / self.P
        carried = n_gas * y / (1 - y.sum())
        vent.imol[self.VOLATILES] = carried
        effluent.imol[self.VOLATILES] -= carried


class CO2Scrubber(bst.VentScrubber):
    """BioSTEAM VentScrubber with one correction.

    BioSTEAM 2.56 computes the water that saturates the scrubbed gas in kmol/h but
    stores it as kg/h, understating it about 18-fold. Mass still balances (the liquor
    makes up the difference); this moves the right amount instead.
    """

    def _run(self):
        super()._run()
        vent, liquor = self.outs
        saturation_kmol = vent.imass["Water"]  # the kmol/h value BioSTEAM computed
        liquor.imass["Water"] += vent.imass["Water"]
        vent.imol["Water"] = saturation_kmol
        liquor.imol["Water"] -= saturation_kmol
        if liquor.imol["Water"] < 0:
            raise EngineInputError("Scrubber wash water is too low to saturate the vent gas.")


def sugar_for(feedstock_name: str) -> str:
    """Which sugar the feed is modelled as. Starchy and lignocellulosic feeds need
    pretreatment steps this prototype doesn't have."""
    name = feedstock_name.lower()
    if any(k in name for k in ("cane", "sucrose", "molasses", "beet")):
        return "Sucrose"
    if any(k in name for k in ("glucose", "dextrose")):
        return "Glucose"
    raise EngineInputError(
        f"Feedstock '{feedstock_name}' is not supported yet: only sugar feeds "
        "(cane or beet juice, molasses, sucrose, glucose) are modelled."
    )


@dataclass
class Plant:
    spec: ProcessSpec
    inputs: dict[str, Traced]
    flowsheet: bst.Flowsheet
    system: bst.System
    notes: list[str] = field(default_factory=list)

    @property
    def units(self) -> dict[str, bst.Unit]:
        return {u.ID: u for u in self.system.units}

    @property
    def feeds(self) -> dict[str, tmo.Stream]:
        return {s.ID: s for s in self.system.feeds}

    @property
    def products(self) -> dict[str, tmo.Stream]:
        return {s.ID: s for s in self.system.products}

    @property
    def ethanol(self) -> tmo.Stream:
        return self.flowsheet.stream["ethanol"]

    def stream_table(self) -> dict[str, dict[str, float]]:
        """kg/h of each component in every feed and product."""
        table = {}
        for s in [*self.system.feeds, *self.system.products]:
            table[s.ID] = {c.ID: float(s.imass[c.ID]) for c in s.chemicals if s.imass[c.ID]}
        return table


def build_flowsheet(spec: ProcessSpec) -> Plant:
    """Return a solved plant for the spec, scaled to the target ethanol output."""
    inp = resolve_inputs(spec)
    m = {k: v.value.magnitude for k, v in inp.items()}
    T_K = inp["fermentation_T"].value.to("K").magnitude
    # Ethanol content of the product, per operating hour (not per calendar hour).
    target_kg_h = (inp["ethanol_output"].value / inp["operating_hours"].value).to("kg/h").magnitude

    sugar = sugar_for(spec.feedstock.name)
    c, y = m["sugar_conversion"], m["ethanol_yield_of_theoretical"]
    f_cells = m["byproduct_to_biomass"]
    if not 0 < c * y:
        raise EngineInputError("Sugar conversion and ethanol yield must both be above zero.")

    bst.settings.set_thermo(create_chemicals())
    fs = bst.Flowsheet(f"kinolabs_{next(_ids)}")
    bst.main_flowsheet.set_flowsheet(fs)

    # --- Feeds -------------------------------------------------------------------
    juice = bst.Stream("juice", T=T_K, units="kg/hr")
    juice.imass[sugar] = _BASIS_JUICE_KG_H * m["sugar_wt_frac"]
    juice.imass["Water"] = _BASIS_JUICE_KG_H * (1 - m["sugar_wt_frac"])
    nutrient = bst.Stream("nutrient", T=298.15, phase="g")
    wash_water = bst.Stream("wash_water", T=298.15)

    # --- Fermentation ---------------------------------------------------------------
    # Of the sugar fed, c is consumed and c*y becomes ethanol. The rest of the consumed
    # sugar, c*(1-y), splits between cell mass (share f) and glycerol. Each reaction's
    # conversion is relative to the glucose still present when it is applied.
    to_cells, to_glycerol = c * (1 - y) * f_cells, c * (1 - y) * (1 - f_cells)
    left_after_ethanol = 1 - c * y
    left_after_cells = left_after_ethanol - to_cells
    ethanol_rxn = tmo.Reaction(ETHANOL_FORMATION, "Glucose", c * y)
    byproduct_rxns = (
        tmo.Reaction(CELL_GROWTH, "Glucose", to_cells / left_after_ethanol if to_cells else 0.0),
        tmo.Reaction(
            GLYCEROL_FORMATION, "Glucose", to_glycerol / left_after_cells if to_glycerol else 0.0
        ),
    )

    M101 = bst.Mixer("M101", ins=(juice, nutrient))

    @M101.add_specification(run=True)
    def dose_nutrient():
        # Exactly the ammonia cell growth consumes, so none is left to enter the columns.
        glucose_equiv = juice.imol["Glucose"] + 2 * juice.imol["Sucrose"]
        nutrient.imol["NH3"] = NH3_PER_GLUCOSE_TO_CELLS * glucose_equiv * c * (1 - y) * f_cells

    R101 = Fermenter(
        "R101",
        ins=M101 - 0,
        outs=("vent", "beer"),
        tau=inp["fermentation_time"].value.to("h").magnitude,
        T=T_K,
        fermentation_reaction=ethanol_rxn,
    )
    R101.byproduct_reactions = byproduct_rxns

    # --- CO2 scrubber: recovers ethanol carried out with the fermentation gas ------
    S101 = CO2Scrubber(
        "S101",
        ins=(wash_water, R101 - 0),
        outs=("co2_vent", "scrubber_liquor"),
        gas=("CO2", "O2", "NH3"),
    )

    @S101.add_specification(run=True)
    def set_wash_water():
        wash_water.imass["Water"] = m["scrubber_water_per_vent"] * R101.outs[0].F_mass

    # --- Distillation ------------------------------------------------------------------
    k = m["reflux_ratio_factor"]
    M102 = bst.Mixer("M102", ins=(R101 - 1, S101 - 1))
    D101 = bst.BinaryDistillation(
        "D101",
        ins=M102 - 0,
        outs=("beer_vapour", "stillage"),
        LHK=("Ethanol", "Water"),
        y_top=m["beer_column_y_top"],
        x_bot=m["beer_column_x_bot"],
        k=k,
    )
    regenerate = bst.Stream("sieve_regenerate")
    M103 = bst.Mixer("M103", ins=(D101 - 0, regenerate))
    D102 = bst.BinaryDistillation(
        "D102",
        ins=M103 - 0,
        outs=("hydrous_ethanol", "rectifier_bottoms"),
        LHK=("Ethanol", "Water"),
        y_top=m["rectifier_y_top"],
        x_bot=m["rectifier_x_bot"],
        k=k,
    )

    # --- Molecular sieve: dries hydrous ethanol past the azeotrope --------------------
    purity = m["ethanol_purity"]
    U101 = bst.MolecularSieve(
        "U101",
        ins=D102 - 0,
        outs=("ethanol", regenerate),
        split=dict(Ethanol=m["sieve_ethanol_recovery"], Water=0.0),
    )

    @U101.add_specification(run=True)
    def meet_purity():
        feed = U101.ins[0]
        ethanol_out = m["sieve_ethanol_recovery"] * feed.imass["Ethanol"]
        water_allowed = ethanol_out * (1 - purity) / purity
        water_in = feed.imass["Water"]
        U101.isplit["Water"] = min(1.0, water_allowed / water_in) if water_in else 0.0

    # --- Stillage separation --------------------------------------------------------------
    bst.SolidsCentrifuge(
        "C101",
        ins=D101 - 1,
        outs=("stillage_cake", "vinasse"),
        split=dict(Yeast=m["centrifuge_biomass_recovery"]),
        solids=("Yeast",),
        moisture_content=m["centrifuge_cake_moisture"],
    )

    system = fs.create_system("ethanol_plant")
    system.molar_tolerance = 1e-9
    system.relative_molar_tolerance = 1e-10
    system.maxiter = 500

    # --- Scale to the target output (flows are linear in the juice rate) ---------------
    ethanol = fs.stream["ethanol"]
    for _ in range(10):
        system.simulate(design_and_cost=False)
        made = ethanol.imass["Ethanol"]
        if made <= 0:
            raise EngineInputError("The process as specified makes no ethanol.")
        ratio = target_kg_h / made
        if abs(ratio - 1) < 1e-6:
            break
        juice.F_mass *= ratio
    else:
        raise RuntimeError("Plant did not converge on the target ethanol output.")

    notes = []
    if spec.feedstock.solids_wt_frac is not None:
        notes.append("Non-sugar feed solids are not modelled yet; feed is sugar and water only.")
    notes.append(
        "The O2 in the vent comes from the lumped by-product reactions that keep "
        "elements balanced; it is not real aeration."
    )
    return Plant(spec=spec, inputs=inp, flowsheet=fs, system=system, notes=notes)
