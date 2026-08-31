# WCA Database Analysis

[![Tests](https://github.com/shihaab453/wca-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/shihaab453/wca-analysis/actions/workflows/tests.yml)

An analysis project built on the [World Cube Association](https://www.worldcubeassociation.org/) results database, covering every official Rubik's Cube competition and competitor on record. The project is structured as three notebooks of increasing difficulty, each answering a set of concrete questions about the data rather than just exploring it.

The goal wasn't just to produce charts. Several questions turned up real data quality bugs in the raw export and results that contradicted the "obvious" answer once tested properly, both of which are documented inline where they happened.

## Highlights

**A naive trend model would have gotten the 3-second world record wrong by years.** Fitting a standard exponential decay to the WR progression gives a strong r² (~0.95) at every point in history, and every version of that model predicted the record would break 3 seconds 2.5 to 4+ years earlier than it actually did. A good fit on historical data is not the same thing as a reliable forecast.

![3x3 world record progression against a naive trend model, showing the model's predicted crossing date well before the record actually happened](outputs/wr_forecast_failure.png)

**There's no "home country advantage", if anything the opposite.** A naive comparison of results at home vs. abroad shows almost nothing. But that comparison is confounded: people who travel to compete are a self-selected, more dedicated group. Restricting to the ~13,900 competitors who have both home and away results and comparing each person against themselves flips the story: the same competitors perform closer to their personal best away from home than at home (paired t-test, p = 1.3e-67).

![Scatter plot comparing each competitor's average performance ratio at home vs away, most points fall below the equal-performance line](outputs/home_advantage.png)

**The USA and China have produced the most competitors by far**, over 58,000 and 28,000 respectively, more than the next several countries combined.

![Bar chart of the top 15 countries by total WCA competitors, led by the USA and China](outputs/top_countries.png)

**The world record doesn't improve steadily, it plateaus for years then jumps.** The gap between new records grew from about 200 days (2003-2010) to nearly 660 days (2019-2026), driven by a 4.5 year plateau between 2018 and 2023, while the size of each new record when it finally happens hasn't shrunk to match.

![3x3 world record single over time, showing long flat plateaus followed by sudden drops](outputs/wr_progression.png)

Full write-ups, including the bugs found and the reasoning behind each methodology choice, are in the notebooks linked below.

## The questions

**Beginner** ([`notebooks/01_beginner.ipynb`](notebooks/01_beginner.ipynb))
1. Which countries have produced the most WCA competitors of all time?
2. What are the top 10 fastest 3x3 single solves ever recorded, and who holds them?
3. How many official WCA competitions have taken place per year, and which countries host the most?

**Intermediate** ([`notebooks/02_intermediate.ipynb`](notebooks/02_intermediate.ipynb))
1. How has the 3x3 world record single progressed over the years, and is improvement slowing down?
2. What does the distribution of 3x3 personal bests look like globally?
3. Which countries have seen the fastest growth in competitor registrations over the last 10 years?

**Advanced** ([`notebooks/03_advanced.ipynb`](notebooks/03_advanced.ipynb))
1. Is there a "home country advantage", do competitors perform better in their own country?
2. Can you identify "breakthrough competitors", people whose world ranking improved the most in a single year?
3. Is the 3x3 world record on trajectory to break the 3 second barrier, and if so when?
4. How has the gender split among WCA competitors changed over time, and does it vary by country?

## Project structure

```
wca-analysis/
├── notebooks/
│   ├── 01_beginner.ipynb
│   ├── 02_intermediate.ipynb
│   └── 03_advanced.ipynb
├── src/
│   └── wca_data.py        # shared loaders for the WCA TSV export
├── tests/
│   └── test_wca_data.py   # unit tests for src/wca_data.py, run in CI
├── .github/workflows/
│   └── tests.yml           # runs the test suite on every push
├── outputs/                # exported chart images used in this README
├── data/raw/                # WCA export, not tracked in git (see Setup)
└── requirements.txt
```

Each notebook question follows a fixed three-cell format: a markdown cell stating the problem, a code cell with the solution, and a markdown cell explaining both what the code does and why the results look the way they do.

## Tests

`src/wca_data.py` has a small `pytest` suite (`tests/test_wca_data.py`) that runs automatically on every push via GitHub Actions. It doesn't use the real WCA export (that's 1.5GB and gitignored, so it isn't available in CI); instead each test builds a tiny fake export folder and checks the loader functions against it, specifically locking in the two data quality bugs found while building this project (duplicate `persons` rows per competitor, and `event_id` silently getting parsed as a mix of `int`/`str` on large files) so they can't silently come back.

```bash
.venv/Scripts/python -m pytest -v
```

## Setup

1. **Download the data.** Get the TSV export from the [WCA's export page](https://www.worldcubeassociation.org/export/results) and extract it into `data/raw/`, so you end up with a folder like `data/raw/WCA_export_YYYYMMDDT.../`. `src/wca_data.py` auto-detects whichever export folder is present.

2. **Create the environment and install dependencies:**

   ```bash
   uv venv
   uv pip install -r requirements.txt
   ```

   (or with plain `venv`/`pip`, if you don't have `uv`:)

   ```bash
   python -m venv .venv
   .venv/Scripts/pip install -r requirements.txt
   ```

3. **Register the Jupyter kernel and open a notebook:**

   ```bash
   .venv/Scripts/python -m ipykernel install --user --name wca-analysis --display-name "wca-analysis"
   .venv/Scripts/python -m jupyter lab
   ```

## Tech stack

Python, pandas, NumPy, Matplotlib, SciPy, Jupyter.

## Data source

This project uses the WCA's public results export. Per the WCA's terms of use:

> This information is based on competition results owned and maintained by the World Cube Association, published at https://worldcubeassociation.org/results as of March 24, 2026.
