# KinoLabs

**KinoLabs turns a scientist's lab recipe into a plan for a real factory.**

You paste in a lab procedure, written in plain English, and say how much you want to make. KinoLabs gives back a report on the plant you would need to build:

- what the process looks like, step by step
- which machines you need, and how big they are
- what it costs to build and to run
- the lowest price you could sell the product at and still break even
- how much CO2 it produces

Every number in the report shows where it came from, so anyone can check it.

Made by Haidar, Qiyun and Kav at the University of Nottingham, for the SCI Bright SCIdea 2027 competition.

---

## How it works

1. **Read the recipe.** AI reads the lab procedure and picks out the key facts: what goes in, which microbe does the work, the temperature, the yield and how much product is wanted. This is the only step that uses AI.
2. **Design the plant.** Standard engineering calculations work out what flows where and how much energy each step needs.
3. **Size and cost it.** The machines are sized and priced, then we work out running costs and the break-even selling price.
4. **Count the carbon.** We add up the emissions from energy use and the CO2 the process gives off.
5. **Write the report.** Everything goes into one report, with a source next to every number.

**Why not just ask a chatbot?** Ask a chatbot the same question twice and you get two different answers. KinoLabs only uses AI to *read* the recipe. Every number after that comes from engineering maths, so the same recipe always gives the same plant and the same price.

---

## This week's goal

By **Wednesday 16 December** we will have a working prototype for one process: **making ethanol by fermentation**.

We're starting with one process on purpose. Doing one properly is our answer to "why not ChatGPT?", and we can check our results against our own university design project and published studies.

The prototype becomes the live demo for the final in London on 23 March, and the evidence behind the business plan due 22 January.

### Day by day

| Day | What we finish | How we know it works |
|---|---|---|
| Thu 10 Dec | The AI reads a procedure and fills in the key facts | Three differently worded versions of the same procedure give the same facts |
| Fri 11 Dec | The plant layout and material flows | Everything that goes in comes out, to within 0.1% |
| Sat 12 Dec | Energy use and the distillation steps | The energy adds up, to within 1% |
| Sun 13 Dec | Machine sizes, costs and the break-even price | Every cost says which method, year and price index it used |
| Mon 14 Dec | Carbon footprint and the PDF report | Every number in the report names its source |
| Tue 15 Dec | Checking our answers | Our costs land within 30% of our university design and a published study |
| Wed 16 Dec | A simple web page and a 3-minute demo video | Someone outside the team can use it without help |

### Who does what

| Area | What it covers | Who |
|---|---|---|
| The engine | Plant layout, material and energy flows, machine sizes | Haidar |
| Reader and demo | Reading the recipe, the web page, the demo video | Qiyun or Kav |
| Money, carbon and proof | Costs, carbon, the report and checking our answers | Qiyun or Kav |

### How we'll know we're done

The prototype is finished when it passes all five of these. Each one answers a question the judges will ask.

- [ ] **The sums add up.** Materials balance to within 0.1% and energy to within 1%, every time.
- [ ] **Same question, same answer.** One procedure written three ways gives exactly the same cost.
- [ ] **Close to reality.** Our costs are within 30% of our university design and a published study.
- [ ] **Every number can be checked.** A judge can click any figure in the report and see where it came from.
- [ ] **Better than a chatbot.** We run the same procedure through ChatGPT three times and show the results side by side with ours.

### Not this week

- Any process other than ethanol (solvents and carbon capture come later)
- User accounts, payments or putting it online (the demo runs on a laptop)
- Detailed equipment design (rough estimates are enough at this stage)
- Sign-off from a chartered engineer (that comes later in the business plan)

---

## Where things live

- **Tasks:** each day's work is a ticket in the [Issues](../../issues) tab. Tick things off as you go.
- **The shared "facts" list:** the list of facts the reader pulls out of a procedure is something all three areas rely on. We agree it together on Thursday, and after that any change is discussed first.
- **Automatic checks:** every time someone uploads changes, GitHub runs our tests automatically and shows a green tick or a red cross.

---

## Running it on your own laptop

You only need this if you're working on the code. Ask Haidar if anything gets stuck.

1. Install **uv**, the tool that sets up everything else. On Windows, open a terminal and run `winget install astral-sh.uv`.
2. Download the project: on this page, click the green **Code** button and follow the steps, or use GitHub Desktop.
3. Open a terminal in the project folder and run `uv sync`. This installs exactly the same versions on every laptop.
4. To check everything works, run `uv run pytest`.
5. To open the demo page, run `uv run streamlit run src/kinolabs/app.py`.

The recipe-reading step needs an API key in a file called `.env`. Copy `.env.example`, rename it to `.env` and paste the key in. Never upload the `.env` file.

**Ground rule:** don't change the main version directly. Make your changes on a separate branch, open a pull request, and wait for the green tick before merging.
