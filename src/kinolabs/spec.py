"""The process spec: the contract between the reader and the engine.

DRAFT. The whole team fixes this format together on Thu 10 Dec; after that every
workstream only needs "spec in, numbers out". Change it by PR, not quietly.

Rules:
- The reader fills a field only when the procedure states it. Anything not stated
  stays None, and the engine applies a documented default with its source. The AI
  never invents a number.
- Units are part of the field name, so the JSON is unambiguous. The engine turns
  them into pint quantities (see kinolabs.units).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Feedstock(_Strict):
    name: str = Field(description="Feedstock as written, e.g. 'corn mash', 'sugarcane juice', 'glucose'.")
    sugar_wt_frac: float | None = Field(
        None, ge=0, le=1, description="Fermentable sugar mass fraction of the feed, if stated."
    )
    solids_wt_frac: float | None = Field(
        None, ge=0, le=1, description="Total solids mass fraction of the feed, if stated."
    )


class Fermentation(_Strict):
    organism: str = Field(description="Organism as written, e.g. 'Saccharomyces cerevisiae'.")
    mode: Literal["batch", "fed-batch", "continuous"] | None = None
    temperature_C: float | None = Field(None, description="Fermentation temperature, degC.")
    pH: float | None = Field(None, ge=0, le=14)
    duration_h: float | None = Field(None, gt=0, description="Fermentation time, hours.")
    sugar_conversion_frac: float | None = Field(
        None, ge=0, le=1, description="Fraction of fermentable sugar consumed."
    )
    ethanol_yield_frac_of_theoretical: float | None = Field(
        None, ge=0, le=1, description="Ethanol yield as a fraction of the 0.511 g/g theoretical."
    )


class Product(_Strict):
    ethanol_purity_wt_frac: float | None = Field(
        None, ge=0, le=1, description="Required ethanol purity, mass fraction (e.g. 0.995 for fuel grade)."
    )


class Scale(_Strict):
    ethanol_t_per_yr: float | None = Field(None, gt=0, description="Target ethanol output, tonnes per year.")
    operating_h_per_yr: float | None = Field(None, gt=0, le=8760)


class ProcessSpec(_Strict):
    process: Literal["bioethanol_fermentation"] = "bioethanol_fermentation"
    feedstock: Feedstock
    fermentation: Fermentation
    product: Product = Field(default_factory=Product)
    scale: Scale = Field(default_factory=Scale)
    reader_notes: list[str] = Field(
        default_factory=list,
        description="Anything ambiguous in the procedure that a human should check. No numbers invented here.",
    )
