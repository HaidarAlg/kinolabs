"""Mon 14 Dec - The report. Workstream: money, carbon and proof.

Jinja2 renders templates/report.html; WeasyPrint turns it into a PDF.
Done when: each number in the PDF names its equation or source.

WeasyPrint needs the GTK/Pango libraries on Windows; it is imported lazily so the
rest of the package works without them.
"""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

_TEMPLATES = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(_TEMPLATES), autoescape=select_autoescape())


def render_html(context: dict) -> str:
    return _env.get_template("report.html").render(**context)


def render_pdf(context: dict, out: Path) -> Path:
    from weasyprint import HTML

    HTML(string=render_html(context)).write_pdf(out)
    return out
