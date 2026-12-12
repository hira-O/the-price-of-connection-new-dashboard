"""Time-series forecasts of the number of objects in orbit, using the methods from the course's time-series
lectures: naive, simple and weighted moving averages, simple exponential smoothing, Holt's linear trend
(double exponential smoothing) and a linear trend line.

Every method is judged the same way: rolling one-step-ahead forecasts for the last ten years (each year is
forecast using only the years before it), scored with MAE, RMSE and MAPE. The method with the lowest RMSE
makes the forecast to 2041, with a 95% prediction interval from its one-step errors.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from .figures import data

START, TEST_FROM, HORIZON_TO = 1990, 2017, 2041
GRID = np.round(np.arange(0.05, 1.0001, 0.05), 2)


def _ses_fit(y: np.ndarray, a: float) -> tuple[np.ndarray, float]:
    """One-step fitted values and the final level."""
    level, fit = y[0], [np.nan]
    for t in range(1, len(y)):
        fit.append(level)
        level = a * y[t] + (1 - a) * level
    return np.array(fit), level


def _holt_fit(y: np.ndarray, a: float, b: float) -> tuple[np.ndarray, float, float]:
    level, trend, fit = y[1], y[1] - y[0], [np.nan, np.nan]
    for t in range(2, len(y)):
        fit.append(level + trend)
        new = a * y[t] + (1 - a) * (level + trend)
        trend = b * (new - level) + (1 - b) * trend
        level = new
    return np.array(fit), level, trend


def _sse(y, fit):
    m = ~np.isnan(fit)
    return float(((y[m] - fit[m]) ** 2).sum())


def ses(y):
    a = min(GRID, key=lambda a: _sse(y, _ses_fit(y, a)[0]))
    fit, level = _ses_fit(y, a)
    return {"params": {"alpha": float(a)}, "fit": fit, "next": lambda h: np.full(h, level)}


def holt(y):
    a, b = min(((a, b) for a in GRID for b in GRID), key=lambda p: _sse(y, _holt_fit(y, *p)[0]))
    fit, level, trend = _holt_fit(y, a, b)
    return {"params": {"alpha": float(a), "beta": float(b)}, "fit": fit,
            "next": lambda h: level + trend * np.arange(1, h + 1)}


def naive(y):
    return {"params": {}, "fit": np.r_[np.nan, y[:-1]], "next": lambda h: np.full(h, y[-1])}


def sma(y, k=3):
    fit = np.r_[[np.nan] * k, [y[t - k:t].mean() for t in range(k, len(y))]]
    return {"params": {"k": k}, "fit": fit, "next": lambda h: np.full(h, y[-k:].mean())}


def wma(y, k=3):
    w = np.arange(1, k + 1, dtype=float)                     # most recent year weighted k, oldest 1
    fit = np.r_[[np.nan] * k, [(y[t - k:t] * w).sum() / w.sum() for t in range(k, len(y))]]
    return {"params": {"weights": "1, 2, 3"}, "fit": fit, "next": lambda h: np.full(h, (y[-k:] * w).sum() / w.sum())}


def linear(y):
    x = np.arange(len(y))
    b1, b0 = np.polyfit(x, y, 1)
    return {"params": {"slope_per_year": float(b1)}, "fit": b0 + b1 * x,
            "next": lambda h: b0 + b1 * (len(y) + np.arange(h))}


METHODS = {
    "Naive (last value)": naive,
    "Moving average (3 years)": sma,
    "Weighted moving average (3 years)": wma,
    "Simple exponential smoothing": ses,
    "Linear trend": linear,
    "Holt's linear trend": holt,
}


@lru_cache(maxsize=1)
def run() -> dict:
    pop = [r for r in data()["population"] if r["year"] >= START]
    years = np.array([r["year"] for r in pop])
    y = np.array([r["total"] for r in pop], dtype=float)

    scores = []
    for name, fn in METHODS.items():
        err, pred = [], []
        for t in range(int(np.where(years == TEST_FROM)[0][0]), len(y)):
            p = float(fn(y[:t])["next"](1)[0])          # fitted on the years before t only
            pred.append(p)
            err.append(y[t] - p)
        e = np.array(err)
        scores.append({"method": name, "mae": float(np.abs(e).mean()), "rmse": float(math.sqrt((e ** 2).mean())),
                       "mape": float((np.abs(e) / y[-len(e):]).mean() * 100), "pred": pred})
    scores.sort(key=lambda s: s["rmse"])
    best = scores[0]["method"]

    h = HORIZON_TO - int(years[-1])
    fut_years = list(range(int(years[-1]) + 1, HORIZON_TO + 1))
    models = {name: fn(y) for name, fn in METHODS.items()}
    m = models[best]
    resid = y - m["fit"]
    sigma = float(np.sqrt(np.nanmean(resid ** 2)))
    p = m["params"]
    if best == "Holt's linear trend":
        a, b = p["alpha"], p["beta"]
        c = [a * (1 + j * b) for j in range(1, h)]
        var = [sigma ** 2 * (1 + sum(cj ** 2 for cj in c[:i])) for i in range(h)]
    else:
        var = [sigma ** 2 * (1 + i) for i in range(h)]
    mid = m["next"](h)
    half = 1.96 * np.sqrt(var)
    return {
        "years": years.tolist(), "y": y.tolist(), "test_years": years[years >= TEST_FROM].tolist(),
        "scores": scores, "best": best, "params": p, "sigma": sigma,
        "fit": {k: v["fit"].tolist() for k, v in models.items()},
        "future": {"years": fut_years, "mid": mid.tolist(), "low": (mid - half).tolist(), "high": (mid + half).tolist(),
                   "others": {k: v["next"](h).tolist() for k, v in models.items() if k != best}},
    }
