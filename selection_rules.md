# Selection rules, written on the 09.10.2026 (before any forecasting results), revised on the 21.12.2026

## Research question
Does the advantage of machine-learning volatility forecasts over classical
estimators grow as stocks become less liquid, and is this explained by
stock liquidity or by country?

## Unit of analysis
One stock = one observation (gap between formula error and ML error).

## Data
- Source: Yahoo Finance via the yfinance package
- Frequency: daily open, high, low, close, volume
- Period: 1 January 2016 to 31 December 2025
- Unadjusted prices are used to measure liquidity (adjusted prices can turn
  negative). JSE prices are quoted in cents and divided by 100. Days on which
  the exchange was closed are removed. Closing prices that are data errors
  (a jump of more than 40% that the next day cancels, to within 10%) are
  deleted for every stock before liquidity is measured; the list is saved in
  results/tables/removed_price_spikes.csv.

## Inclusion rules (applied to every candidate)
1. History starting on or before 31 January 2016
2. At most 30% of days with an unchanged closing price
3. No gap longer than 20 days and no zero or negative prices
4. Still trading on 1 December 2025 or later (not delisted or suspended
   during the test period)
5. Primary listing in the country only. Secondary listings of foreign
   companies (for example BHP or Glencore on the JSE) are excluded
6. One line per company. If a company has several lines, keep the
   most traded one. This identifies the main line and has nothing to
   do with forecasting results
7. Ordinary shares only. No notes, BEE vehicles or funds

How rules 5 to 7 are applied: rule 6 keeps, for each company name, the line
with the highest average value traded in USD. Rule 7 is applied through the
source lists (United States: common stock only; Brazil: tickers ending in
3, 4, 5 or 6, which removes depositary receipts and funds; India: series EQ
and BE) and by reading the names
of the stocks that pass rules 1 to 4. Rule 5 is applied the same way, and each
exclusion is written in the notebook with its reason.

## Liquidity measures (computed from price history)
- Amihud illiquidity (average |return| / traded value in USD, times 10^6):
  defines the liquidity bands
- Share of zero-return days: used for rule 2 and as a robustness check on the
  bands (it needs no currency conversion)
- Descriptive: average daily value traded in USD, share of zero-volume days

## Sampling procedure
Countries: US, Switzerland, Brazil, India, South Africa, Egypt
- Step 1: take the list of listed companies for each country and draw 20 at
  random, seed 42
- Step 2: download prices, compute measured liquidity, apply inclusion rules
- Step 3: sort the stocks that pass into liquidity bands, defined as decades
  of the Amihud measure (L1 below 0.001 to L5 of 1 and above) and identical
  for all countries. If a band holds very few stocks, adjacent bands are
  merged and the merge is logged below
- Random seed: 42

## Forecasting setup
- Target: realized volatility over the next 21 trading days (standard
  deviation of the daily log returns over those days)
- Classical estimators: close-to-close, Parkinson, Garman-Klass, Yang-Zhang,
  each computed on the last 21 trading days
- ML models: regularised linear regression and gradient boosting, using the
  past estimates, past returns, share of zero-return days and value traded
- Split: train 2016 to 2021, validation 2022, test 2023 to 2025
- Error: squared error between forecast and realized volatility, averaged
  over the test period, for each stock; the gap is the error of the best
  formula minus the error of the best ML model
- Inference: block bootstrap, because consecutive 21-day windows overlap
- The estimator code is validated on simulated prices

## Data sources
- South Africa, Egypt, Switzerland: StockAnalysis lists; Switzerland
  restricted to the domestic universe with the Swiss Performance Index
  table on Wikipedia
- India: NSE official file (series EQ and BE)
- Brazil: Yahoo Finance screener (all lines of the Sao Paulo exchange), with
  depositary receipts and funds removed
- United States: Nasdaq Trader symbol files
- Prices and exchange rates: Yahoo Finance

## Known limits
- StockAnalysis lists are cut at 500 rows, so India uses the official NSE
  file. The official Brazilian register (CVM) blocks access from outside
  Brazil, and the StockAnalysis list for Brazil is cut at 500 lines, almost
  all of them depositary receipts, so the Yahoo Finance screener is used.
  It only contains stocks that Yahoo currently lists.
- Yahoo Finance only keeps current listings, and the Brazilian and Swiss
  universes come from recent files, so companies that stopped trading
  earlier are missed (survivorship bias).
- The 30% rule removes most very illiquid stocks, so the illiquid end of the
  range is truncated.
- Liquidity in USD is distorted by large currency moves (mainly Egypt).
- Few Indian stocks pass the history rule (most of those drawn were listed
  after 2016), so India has only a handful of stocks in the final sample.
- Yahoo Finance returns nothing for some of the drawn stocks; they are listed
  in the notebook and left out.
- About 20 stocks per country, so results are exploratory.
- Large daily moves that do not reverse are kept, because they may be real
  (crash, takeover) or an unadjusted stock split that cannot be told apart
  from the data; the ten largest are listed in results/tables/largest_returns.csv.
- Realized volatility is a proxy, built from closing prices, which may
  slightly favour the close-to-close formula.

## Changes
Any change to these rules after today will be logged here with its date
and reason. No stock is added or dropped based on forecasting results.
- 09.10.2026: Kenya and Nigeria removed from the candidate countries. Yahoo
  Finance returned no data for the tested large stocks (Safaricom, Equity
  Group, KCB, Zenith Bank, GTCO, Dangote Cement) and does not list Safaricom
  or Zenith Bank. Egypt added as sixth country (3 of 3 tested stocks gave
  about 2,470 daily rows from January 2016). Reason: data availability only,
  no forecasting results used.
- 19.10.2026: Rules 5, 6 and 7 added after the first list checks (foreign
  secondary listings, duplicate lines of the same company, non-ordinary
  securities). Liquidity bands fixed as decades of the Amihud measure.
  Reason: data quality only, no forecasting results used.
- 21.12.2026: Sampling simplified to match the approved proposal: 20 stocks
  drawn at random per country, without size groups, and all stocks passing
  the rules kept (instead of at most 2 per band). Amihud defines the bands
  and the share of zero-return days is used for rule 2 and as a robustness
  check. Forecasting setup completed (models, error measure, bootstrap).
  Brazil list taken from the Yahoo Finance screener instead of the CVM
  register, which blocks access from outside Brazil.
  The two least liquid bands (Amihud 1 to 10, and 10 and above) merged into
  one (L5, 1 and above), because the last one held a single stock.
  Reason: time, simplicity, data access and a nearly empty band, no
  forecasting results used.

- 21.12.2026 (later): Price error filter added. A first run of the models
  showed one closing price of SNT.JO quoted 100 times too low on one day
  (10 January 2025), which dominated the test error and distorted its
  Amihud measure. The filter is mechanical (see Data), applies to every
  stock and was not tuned on forecasting results; it deletes rows, no stock
  is added or dropped by hand because of it.

## Tools used
Claude (Anthropic) for planning, code and prose help. The code it wrote is
marked in each notebook and listed in the paper appendix.
