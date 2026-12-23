# Beyond Developed vs. Emerging: Volatility Forecasting Accuracy as a Function of Liquidity

Advanced Data Analytics, HEC Lausanne, autumn 2026 (individual project)

This project tests whether machine-learning models forecast stock volatility
better than classical formula-based estimators (close-to-close, Parkinson,
Garman-Klass, Yang-Zhang), and whether their advantage grows as stocks become
less liquid. It uses daily prices of about 20 randomly drawn stocks in each
of six countries: United States, Switzerland, Brazil, India, South Africa and
Egypt, 2016 to 2025.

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

Shared functions are in `functions.py`. Everything was run in the Nuvolos
workspace, with no resource beyond it.

Every notebook finds the project folder by itself (the folder where the
notebook is opened), so no path has to be edited. Open Jupyter in the project
folder and run the notebooks in order.

Running times (Nuvolos): notebook 1 about 2 minutes, notebooks 2 to 5 about
10 to 15 seconds each.

Data note: the results of the paper use the download of 21 December 2026.
Yahoo Finance and the lists of listed companies change over time, so running
notebook 1 again gives a slightly different sample and different prices, and
therefore slightly different numbers. To reproduce the paper exactly, use the
files `sample.csv`, `dataset.csv` and `fx.csv` of that download (available on
request) and start at notebook 2.

Reproducibility note: ridge results are identical from one machine to another.
Gradient boosting can differ slightly between machines and scikit-learn
versions (about 0.6 points on the mean error reduction in our tests), so its
figures may not match the paper to the last digit.

## Data
- Prices and exchange rates: Yahoo Finance, through the yfinance package.
  They are subject to Yahoo's terms of use, so they are not stored in this
  repository: notebook 1 downloads them again.
- Lists of listed companies: StockAnalysis (South Africa, Egypt,
  Switzerland), Yahoo Finance screener (Brazil), NSE (India), Nasdaq Trader
  (United States).
- Cleaning steps and the rules for choosing stocks are in `selection_rules.md`,
  written before any forecasting result.

## Robustness check without the price-error filter
The paper reports the results without the price-error filter (Section 4.2).
To reproduce them, copy the project folder, set `USE_PRICE_FILTER = False` in
the first cell of `2_screen_liquidity.ipynb`, open Jupyter in the copy (each 
notebook finds its own folder) and run notebooks 2 to 5. The numbers are in
`results/tables/gap_by_band.csv` and `slope_tests.csv` of the copy. Do not run
this in the main folder: it overwrites the main results.

## Tools
Claude (Anthropic) was used for planning, code and prose. The code it wrote
is marked in each notebook and listed in the appendix of the paper.
