"""Step 1, the reader: the only step that uses AI.

Turns a plain-English lab procedure into a ProcessSpec. It extracts what the text
says and nothing more; every number after this is computed by deterministic code.

Done when (Thu 10 Dec): three differently worded write-ups of the same procedure
give the same spec. See tests/test_reader.py.
"""

from __future__ import annotations

import anthropic

from kinolabs.spec import ProcessSpec

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """\
You read laboratory procedures for bioethanol production by fermentation and fill in a
structured process spec.

Extract only what the procedure states. If a value is not stated, leave the field null;
do not estimate, assume typical values or convert from memory. Normalise units to the
ones named in the field (degC, hours, mass fractions 0-1, tonnes per year). Write
organism and feedstock names in their standard form (e.g. "Saccharomyces cerevisiae").
Put anything ambiguous that a process engineer should check in reader_notes, without
numbers you made up.
"""


class ReaderError(RuntimeError):
    pass


def read_procedure(text: str, client: anthropic.Anthropic | None = None) -> ProcessSpec:
    client = client or anthropic.Anthropic()
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
        output_format=ProcessSpec,
        output_config={"effort": "medium"},
        # Organism names can trip a safety classifier; on a decline the API reruns the
        # request on a fallback model instead of returning nothing.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise ReaderError(f"Model declined to read the procedure: {response.stop_details}")
    if response.stop_reason == "max_tokens":
        raise ReaderError("Spec was cut off at max_tokens.")
    if response.parsed_output is None:
        raise ReaderError("Reader returned no spec.")
    return response.parsed_output
