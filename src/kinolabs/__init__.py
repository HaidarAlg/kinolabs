"""KinoLabs: lab procedure in, investable plant design out.

Pipeline (see README):
    1. reader     - AI turns a written procedure into a ProcessSpec  (the only AI step)
    2. engine     - flowsheet and mass balance
    3. engine     - energy balance and thermodynamics
    4. engine     - sizing; economics - CAPEX, OPEX, NPV, minimum selling price
    5. carbon     - emissions; report - PDF with an audit trail
    6. validation - benchmarks and the ChatGPT comparison
"""

__version__ = "0.1.0"
