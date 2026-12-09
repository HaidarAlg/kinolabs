# KinoLabs

Software that turns a scientist's lab procedure into an investable plant design:
flowsheet, mass and energy balance, sized equipment, CAPEX, OPEX, minimum selling
price and carbon footprint. **Every number traces back to an equation or a source.**

Bright SCIdea 2027 · Haidar, Qiyun and Kav · University of Nottingham

## This week: bioethanol prototype (Thu 10 – Wed 16 Dec)

One process done properly: bioethanol by fermentation. AI reads the procedure;
deterministic Python computes every number, so the same procedure always gives the
same plant and the same price.

```
Lab procedure (plain English)
  │
  ▼  1 · Reader (AI)                 src/kinolabs/reader.py      Thu 10
ProcessSpec                          src/kinolabs/spec.py
  │  ── deterministic from here ──
  ▼  2 · Flowsheet + mass balance    src/kinolabs/engine/flowsheet.py   Fri 11
  ▼  3 · Energy + thermodynamics     src/kinolabs/engine/energy.py      Sat 12
  ▼  4 · Sizing + economics          engine/sizing.py, economics.py     Sun 13
  ▼  5 · Carbon + report             carbon.py, report/                 Mon 14
Investor-ready report ──▶ 6 · Validation (CHEE3006, published study, ChatGPT x3)  Tue 15
Demo page                            src/kinolabs/app.py                Wed 16
```

Tasks live in [Issues](../../issues) under the **Prototype** milestone.

| Workstream | Covers | Owner |
|---|---|---|
| Engine | Flowsheet, mass and energy balance, thermodynamics, sizing | Haidar |
| Reader and demo | AI reader, spec format, web page, recording | Qiyun or Kav |
| Money, carbon and proof | Costing, economics, carbon, report, validation, ChatGPT test | Qiyun or Kav |

### Done means

- [ ] **Balances close.** Mass within 0.1%, energy within 1%, every run.
- [ ] **Same input, same answer.** One procedure, three wordings, identical CAPEX.
- [ ] **Close to reality.** CAPEX and MESP within 30% (AACE Class 4) of CHEE3006 and a published study.
- [ ] **Every number checkable.** Any figure in the report shows where it came from.
- [ ] **Beats the chatbot.** ChatGPT x3 recorded side by side with ours.

These are placeholders in `tests/test_done_means.py`; un-skip each one when its piece lands.

## Setup

Needs [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you).

```bash
# install uv once:  pip install uv   (or: winget install astral-sh.uv)
git clone https://github.com/HaidarAlg/kinolabs.git
cd kinolabs
uv sync                 # creates .venv from uv.lock: identical on every laptop
uv run pytest           # offline tests (what CI runs)
```

For the reader, sign in to the Claude API once: `ant auth login` (or put
`ANTHROPIC_API_KEY=...` in a `.env` file, see `.env.example`). Then:

```bash
uv run pytest -m live                         # reader test: three wordings -> one spec
uv run streamlit run src/kinolabs/app.py      # demo page
```

In VS Code, pick `.venv` as the interpreter; notebooks for exploring go in `notebooks/`.

**PDF report on Windows:** WeasyPrint needs GTK. Install the
[GTK3 runtime](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases)
or skip PDF output locally; everything else works without it.

## Working together

- Branch off `main`, open a PR, let CI go green, merge. Don't push straight to `main`.
- `uv add <package>` to add a dependency, and commit `uv.lock` with it.
- The spec format (`src/kinolabs/spec.py`) is the contract between workstreams.
  Change it by PR, with everyone tagged.
- Every engine output is a `units.Traced` value: a pint quantity plus its source.

## Not this week

Other processes (solvent separation, amine CO2 capture), accounts, payments, hosting,
rigorous column design, chartered-engineer sign-off.
