"""Functions shared by the notebooks of the project.

Written with Claude (Anthropic), which was asked to write the volatility
estimators, the realized volatility target and the price simulator.
"""
import numpy as np
import pandas as pd

WINDOW = 21


def clean_ohlc(df):
    """Prepares the daily bars of one stock, sorted by date.

    Rows without a valid closing price are dropped. A missing or non-positive
    open, high or low is replaced by the close (a day with no information
    inside the day). The high and the low are then widened so that they
    contain the open and the close. Returns the cleaned frame, the number of
    rows dropped and the number of rows whose open, high or low was changed."""
    prices = ["Open", "High", "Low", "Close"]
    out = df[df["Close"].notna() & (df["Close"] > 0)].copy()
    dropped = len(df) - len(out)
    before = out[prices].copy()
    for col in ["Open", "High", "Low"]:
        bad = out[col].isna() | (out[col] <= 0)
        out.loc[bad, col] = out.loc[bad, "Close"]
    out["High"] = out[prices].max(axis=1)
    out["Low"] = out[prices].min(axis=1)
    changed = int((out[prices] != before).any(axis=1).sum())
    return out, dropped, changed


def volatility_estimates(ohlc, n=WINDOW):
    """Daily volatility estimated on the last n trading days, for one stock
    sorted by date: close-to-close, Parkinson, Garman-Klass and Yang-Zhang."""
    o, h, l, c = (np.log(ohlc[k]) for k in ["Open", "High", "Low", "Close"])
    ret = c.diff()
    overnight = o - c.shift(1)
    open_close = c - o
    hl = h - l
    rogers_satchell = (h - c) * (h - o) + (l - c) * (l - o)
    k = 0.34 / (1.34 + (n + 1) / (n - 1))

    out = pd.DataFrame(index=ohlc.index)
    out["sigma_cc"] = ret.rolling(n).std()
    out["sigma_pk"] = np.sqrt((hl ** 2).rolling(n).mean() / (4 * np.log(2)))
    gk = 0.5 * hl ** 2 - (2 * np.log(2) - 1) * open_close ** 2
    out["sigma_gk"] = np.sqrt(gk.rolling(n).mean().clip(lower=0))
    yz = overnight.rolling(n).var() + k * open_close.rolling(n).var() + (1 - k) * rogers_satchell.rolling(n).mean()
    out["sigma_yz"] = np.sqrt(yz.clip(lower=0))
    return out


def realized_volatility_next(close, n=WINDOW):
    """Standard deviation of the daily log returns over the next n trading days."""
    ret = np.log(close).diff()
    return ret.rolling(n).std().shift(-n)


def simulate_ohlc(n_days, sigma, overnight_share, steps=500, seed=42):
    """Daily open, high, low, close of a driftless random walk with a known
    daily volatility sigma. A share of the daily variance comes from the gap
    between yesterday's close and today's open, the rest from a path of
    `steps` small moves inside the day."""
    rng = np.random.default_rng(seed)
    gap = rng.normal(0, sigma * np.sqrt(overnight_share), n_days)
    moves = rng.normal(0, sigma * np.sqrt((1 - overnight_share) / steps), (n_days, steps))
    path = np.concatenate([np.zeros((n_days, 1)), np.cumsum(moves, axis=1)], axis=1)
    close = np.cumsum(gap + path[:, -1])
    open_ = close - path[:, -1]
    return pd.DataFrame({
        "Open": 100 * np.exp(open_),
        "High": 100 * np.exp(open_ + path.max(axis=1)),
        "Low": 100 * np.exp(open_ + path.min(axis=1)),
        "Close": 100 * np.exp(close),
    })


TRAIN_END = "2021-12-31"
VALID_END = "2022-12-31"
FEATURES = ["sigma_cc", "sigma_pk", "sigma_gk", "sigma_yz", "sigma_cc_5", "sigma_cc_63",
            "abs_ret", "zero_share_21", "log_value_21"]


def make_features(g):
    """Inputs of the machine learning models for one stock sorted by date.
    Needs the columns ret, value_usd and the four estimators. Every feature
    uses only days up to and including day t."""
    ret = g["ret"]
    out = pd.DataFrame(index=g.index)
    out["sigma_cc_5"] = ret.rolling(5).std()
    out["sigma_cc_63"] = ret.rolling(63).std()
    out["abs_ret"] = ret.abs()
    out["zero_share_21"] = (ret == 0).where(ret.notna()).rolling(WINDOW).mean()
    out["log_value_21"] = np.log(g["value_usd"].rolling(WINDOW).mean().clip(lower=1))
    return out


def target_end_date(dates, n=WINDOW):
    """Last day covered by the target of each row (n trading days later),
    for one stock sorted by date. Used to keep targets that overlap the next
    period out of the training and validation sets."""
    return dates.shift(-n)


def find_price_spikes(close, jump=0.4, tol=0.1):
    """True on the days where the close is a data error: the log return into
    the day is larger than `jump` in absolute value and the next day brings
    the price back (the two returns cancel to within `tol`). Takes the close
    prices of one stock sorted by date."""
    ret = np.log(close.where(close > 0)).diff()
    return (ret.abs() > jump) & ((ret + ret.shift(-1)).abs() < tol)


def loss_matrix(forecast, target, kind):
    """Loss of a forecast against the target (same shape, dates x stocks).
    kind = "mse": squared error. kind = "mae": absolute error. kind = "qlike": QLIKE on the variance, with
    forecast and target floored at 0.0001 because it needs positive values."""
    if kind == "mse":
        return (forecast - target) ** 2
    if kind == "mae":
        return (forecast - target).abs() if hasattr(forecast, "abs") else np.abs(forecast - target)
    ratio = (np.maximum(target, 1e-4) / np.maximum(forecast, 1e-4)) ** 2
    return ratio - np.log(ratio) - 1


def stock_loss(loss, weights):
    """Weighted average loss of each stock. `loss` is a dates x stocks array
    with NaN where the stock has no forecast that day, `weights` has one
    weight per date (all ones for the real sample, bootstrap counts otherwise)."""
    ok = ~np.isnan(loss)
    total = np.where(ok, loss, 0.0).T @ weights
    count = ok.T @ weights
    return np.where(count > 0, total / np.where(count > 0, count, 1), np.nan)


def block_weights(n_dates, block, rng):
    """One moving block bootstrap draw over calendar dates: blocks of `block`
    consecutive dates are drawn with replacement until n_dates are covered.
    Returns how many times each date is drawn. The same draw is used for all
    stocks, which keeps the dependence between stocks and over time."""
    n_blocks = int(np.ceil(n_dates / block))
    starts = rng.integers(0, n_dates - block + 1, n_blocks)
    weights = np.zeros(n_dates)
    for s in starts:
        weights[s:s + block] += 1
    return weights


def stratified_draw(groups, rng):
    """One bootstrap draw of stocks: positions drawn with replacement inside
    each group (same number of stocks per group as in the sample)."""
    groups = np.asarray(groups)
    out = np.empty(len(groups), dtype=int)
    for g in np.unique(groups):
        pos = np.flatnonzero(groups == g)
        out[pos] = rng.choice(pos, size=len(pos), replace=True)
    return out
