# Beyond Developed vs. Emerging: Volatility Forecasting Accuracy as a Function of Liquidity

Advanced Data Analytics, HEC Lausanne, autumn 2026 (individual project)
Author: Léna Boutekedjiret

This project tests whether machine-learning models forecast stock volatility
better than classical formula-based estimators (close-to-close, Parkinson,
Garman-Klass, Yang-Zhang), and whether their advantage grows as stocks become
less liquid. It uses daily prices of about 20 randomly drawn stocks in each
of six countries: United States, Switzerland, Brazil, India, South Africa and
Egypt, 2016 to 2025.

## What is in the repository
- `paper/`: the paper (`paper.tex`, `references.bib`, the LaTeX tables written by
  notebook 6 in `paper/tables/`) and its PDF.
- `1_get_data.ipynb` to `6_paper_tables.ipynb`: one notebook per stage.
- `functions.py`: code shared by the notebooks.
- `results/`: the tables (`results/tables/`) and figures (`results/figures/`)
  of the paper, as saved by the notebooks.
- `selection_rules.md`: the rules for choosing stocks, written before any
  forecasting result.
- `requirements.txt`: the packages needed.
- The recording of the project (about 15 minutes): see "Recording" below.

## Install
    pip install -r requirements.txt

## Run, in this order
Each notebook covers one stage and runs from top to bottom in a fresh kernel.
1. `1_get_data.ipynb`: lists of listed companies, random sample, prices and
   exchange rates (about 2 minutes, needs an internet connection)
2. `2_screen_liquidity.ipynb`: liquidity measures, data-quality rules,
   liquidity bands
3. `3_volatility_estimators.ipynb`: the four estimators, the target, and a
   check of the code on simulated prices
4. `4_ML_models.ipynb`: regularised linear regression and gradient boosting
5. `5_analysis.ipynb`: gap between formula and ML errors by liquidity band,
   block bootstrap, figures and tables of the paper
6. `6_paper_tables.ipynb`: writes the tables of the paper as LaTeX files
   (`paper/tables/`) from the result files, so that no number of a table is
   typed by hand

Shared functions are in `functions.py`. Everything was run in the Nuvolos
workspace, with no resource beyond it.

Every notebook finds the project folder by itself (the folder where the
notebook is opened), so no path has to be edited. Open Jupyter in the project
folder and run the notebooks in order.

Running times (Nuvolos): notebook 1 about 2 minutes, notebooks 2 to 6 about
10 to 15 seconds each.

## Paper
The paper is typeset in the SIAM article style (class files of the SIAM
template on Overleaf, not copied here). To compile it, create a project from the
SIAM template on Overleaf, upload `paper.tex`, `references.bib`, the folder
`tables/` (from `paper/tables/`) and the two figures of `results/figures/`
(in a folder `figures/`), and compile with pdfLaTeX and BibTeX. The figures and
the tables are written by notebooks 5 and 6.

## Data and licence
- Prices and exchange rates: Yahoo Finance, through the `yfinance` package.
- Lists of listed companies: StockAnalysis (South Africa, Egypt, Switzerland),
  Yahoo Finance screener (Brazil), NSE (India), Nasdaq Trader (United States).

Licence statement: the data are third-party data that are not licensed here
for redistribution. Yahoo Finance data are provided under the Yahoo terms of
service, and the lists come from the websites of StockAnalysis, the NSE and
Nasdaq Trader, under their own terms of use. No licence to redistribute them
was obtained, so the raw data are not stored in this repository (and `data/` and `lists/` are left out
by `.gitignore`): notebook 1 downloads them again, with the code and the
sources listed above. The saved results in `results/` (statistics computed from
the data) are published.

Data note: the results of the paper use the download of 21 December 2026.
Yahoo Finance and the lists of listed companies change over time, so running
notebook 1 again gives a slightly different sample and different prices, and
therefore slightly different numbers. The saved output of the run used in the
paper is in `results/`, and notebooks 2 to 6 were run on the files `sample.csv`,
`dataset.csv` and `fx.csv` of that download (the author can provide them to the
teaching team on request, for use only in the grading of this project). To
reproduce the paper from them, put them in a folder `data/` and start at
notebook 2.

Reproducibility note: ridge results are identical from one machine to another.
Gradient boosting can differ slightly between machines and scikit-learn
versions (about 0.6 points on the mean error reduction in our tests), so its
figures may not match the paper to the last digit.

Cleaning steps and the rules for choosing stocks are in `selection_rules.md`.

## Robustness check without the price-error filter
The paper reports the results without the price-error filter (Section 4.2).
To reproduce them, copy the project folder, set `USE_PRICE_FILTER = False` in
the first cell of `2_screen_liquidity.ipynb`, open Jupyter in the copy (each
notebook finds its own folder) and run notebooks 2 to 5. The numbers are in
`results/tables/gap_by_band.csv` and `slope_tests.csv` of the copy. Do not run
this in the main folder: it overwrites the main results.

## Recording
The recording of the project (about 15 minutes) is:
https://drive.google.com/file/d/1k2k4OV4aZEBb942z-4MG1ln8sX-jIkSy/view?usp=sharing.

## Tools
Claude (Anthropic) was used for planning, code and prose. The code it wrote is
marked in each notebook and in `functions.py`, and listed in the appendix of
the paper.
