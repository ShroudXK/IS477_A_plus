"""Q1: How does the average daily number of reported traffic crashes in Chicago
differ between days with and without precipitation?

Input:  data/integrated/daily.csv (one row per day, 2023-01-01 to 2024-12-31)
Output: results/q1_*.csv and results/q1_*.png

Definition used throughout: a day is "wet" (wet_day = 1) only when the measured
precipitation prcp_mm is greater than 0. Days with only a trace of precipitation
(prcp_trace = True, prcp_mm = 0) count as dry. This is the same wet_day column
that scripts/clean_data.py creates.

    python scripts/analyze_q1.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no screen needed; same backend on every OS
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DAILY = PROJECT_ROOT / "data" / "integrated" / "daily.csv"
OUT_DIR = PROJECT_ROOT / "results"

# Fixed settings so the PNG files do not carry a version string or a date.
PNG_METADATA = {"Software": None}
plt.rcParams.update({"font.family": "DejaVu Sans"})

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PRCP_BINS = [
    ("Dry, no precipitation", lambda d: (d["wet_day"] == 0) & ~d["prcp_trace"]),
    ("Dry, trace only", lambda d: (d["wet_day"] == 0) & d["prcp_trace"]),
    ("Wet, 0.1-2.5 mm", lambda d: (d["prcp_mm"] > 0) & (d["prcp_mm"] <= 2.5)),
    ("Wet, 2.6-10 mm", lambda d: (d["prcp_mm"] > 2.5) & (d["prcp_mm"] <= 10)),
    ("Wet, over 10 mm", lambda d: d["prcp_mm"] > 10),
]


def fmt(value, digits=4):
    """Write numbers the same way on every OS (fixed rounding, no -0.0)."""
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    value = round(float(value), digits)
    return f"{value + 0.0:.{digits}f}"


def fmt_p(p):
    """p-values can be very small, so keep 4 significant digits."""
    return f"{float(p):.4g}"


def save_csv(rows, name):
    path = OUT_DIR / name
    pd.DataFrame(rows).to_csv(path, index=False, lineterminator="\n")
    print(f"Saved {path.relative_to(PROJECT_ROOT).as_posix()}")


def save_png(fig, name):
    path = OUT_DIR / name
    fig.savefig(path, dpi=120, metadata=PNG_METADATA)
    plt.close(fig)
    print(f"Saved {path.relative_to(PROJECT_ROOT).as_posix()}")


def describe(counts):
    return {
        "days": len(counts),
        "mean": fmt(counts.mean()),
        "median": fmt(counts.median(), 1),
        "sd": fmt(counts.std(ddof=1)),
        "min": int(counts.min()),
        "max": int(counts.max()),
    }


def ols_wet_effect(daily, controls):
    """Linear regression crash_count ~ wet_day + dummies(controls).
    Returns the wet_day coefficient, its standard error, and the two-sided p-value."""
    X = pd.get_dummies(daily[controls].astype(str), drop_first=True, dtype=float)
    X.insert(0, "wet_day", daily["wet_day"].astype(float))
    X.insert(0, "intercept", 1.0)
    X = X.to_numpy()
    y = daily["crash_count"].to_numpy(dtype=float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - X.shape[1]
    sigma2 = resid @ resid / dof
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = float(np.sqrt(cov[1, 1]))
    t = beta[1] / se
    p = 2 * stats.t.sf(abs(t), dof)
    return float(beta[1]), se, float(p), dof


def main():
    OUT_DIR.mkdir(exist_ok=True)
    daily = pd.read_csv(DAILY, parse_dates=["date"])
    daily["prcp_trace"] = daily["prcp_trace"].astype(str).str.lower() == "true"
    assert len(daily) == 731, f"expected 731 days, found {len(daily)}"
    assert daily["date"].is_unique
    daily["weekday"] = daily["date"].dt.day_name()
    daily["month"] = daily["date"].dt.month
    daily["year"] = daily["date"].dt.year

    wet = daily.loc[daily["wet_day"] == 1, "crash_count"]
    dry = daily.loc[daily["wet_day"] == 0, "crash_count"]

    # 1. Wet vs dry summary.
    rows = [
        {"group": "Dry day (wet_day = 0)", **describe(dry)},
        {"group": "Wet day (wet_day = 1)", **describe(wet)},
        {"group": "All days", **describe(daily["crash_count"])},
    ]
    save_csv(rows, "q1_summary.csv")

    # 2. Difference and tests.
    diff = wet.mean() - dry.mean()
    welch = stats.ttest_ind(wet, dry, equal_var=False)
    mwu = stats.mannwhitneyu(wet, dry, alternative="two-sided")
    adj_wd = ols_wet_effect(daily, ["weekday"])
    adj_wd_month = ols_wet_effect(daily, ["weekday", "month", "year"])
    tests = [
        {"measure": "mean_difference_wet_minus_dry", "value": fmt(diff), "p_value": ""},
        {"measure": "percent_difference_vs_dry", "value": fmt(100 * diff / dry.mean(), 2), "p_value": ""},
        {"measure": "median_difference_wet_minus_dry", "value": fmt(wet.median() - dry.median(), 1), "p_value": ""},
        {"measure": "welch_t_statistic", "value": fmt(welch.statistic), "p_value": fmt_p(welch.pvalue)},
        {"measure": "mann_whitney_u_statistic", "value": fmt(mwu.statistic, 1), "p_value": fmt_p(mwu.pvalue)},
        {"measure": "ols_wet_effect_adjusted_for_weekday", "value": fmt(adj_wd[0]), "p_value": fmt_p(adj_wd[2])},
        {"measure": "ols_wet_effect_se_adjusted_for_weekday", "value": fmt(adj_wd[1]), "p_value": ""},
        {"measure": "ols_wet_effect_adjusted_for_weekday_month_year", "value": fmt(adj_wd_month[0]), "p_value": fmt_p(adj_wd_month[2])},
        {"measure": "ols_wet_effect_se_adjusted_for_weekday_month_year", "value": fmt(adj_wd_month[1]), "p_value": ""},
    ]
    save_csv(tests, "q1_tests.csv")

    # 3. By precipitation amount (trace days shown on their own).
    bins = []
    for label, rule in PRCP_BINS:
        counts = daily.loc[rule(daily), "crash_count"]
        bins.append({"precipitation_group": label, **describe(counts)})
    assert sum(b["days"] for b in bins) == len(daily)
    save_csv(bins, "q1_by_precipitation.csv")

    # 4. By weekday, so the comparison is not driven by weekday mix.
    by_day = []
    for day in WEEKDAYS:
        sub = daily[daily["weekday"] == day]
        d_mean = sub.loc[sub["wet_day"] == 0, "crash_count"].mean()
        w_mean = sub.loc[sub["wet_day"] == 1, "crash_count"].mean()
        by_day.append({
            "weekday": day,
            "dry_days": int((sub["wet_day"] == 0).sum()),
            "wet_days": int((sub["wet_day"] == 1).sum()),
            "dry_mean": fmt(d_mean),
            "wet_mean": fmt(w_mean),
            "difference": fmt(w_mean - d_mean),
        })
    save_csv(by_day, "q1_by_weekday.csv")

    # 5. Figures.
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.boxplot([dry.to_numpy(), wet.to_numpy()], showmeans=True)
    ax.set_xticks([1, 2], [f"Dry days (n={len(dry)})", f"Wet days (n={len(wet)})"])
    ax.set_ylabel("Reported crashes per day")
    ax.set_title("Daily crashes in Chicago, 2023-2024\n(wet = measured precipitation > 0 mm; triangles = means)")
    fig.tight_layout()
    save_png(fig, "q1_daily_crashes_wet_vs_dry.png")

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    labels = [f"{b['precipitation_group']}\n(n={b['days']})" for b in bins]
    ax.bar(range(len(bins)), [float(b["mean"]) for b in bins], color=["#9ecae1", "#c6dbef", "#4292c6", "#2171b5", "#08519c"])
    ax.set_xticks(range(len(bins)), labels, fontsize=8)
    ax.set_ylabel("Mean reported crashes per day")
    ax.set_title("Mean daily crashes by precipitation amount, Chicago 2023-2024")
    fig.tight_layout()
    save_png(fig, "q1_mean_crashes_by_precipitation.png")

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    x = np.arange(len(WEEKDAYS))
    ax.bar(x - 0.2, [float(r["dry_mean"]) for r in by_day], 0.4, label="Dry days", color="#c6dbef")
    ax.bar(x + 0.2, [float(r["wet_mean"]) for r in by_day], 0.4, label="Wet days", color="#2171b5")
    ax.set_xticks(x, [d[:3] for d in WEEKDAYS])
    ax.set_ylabel("Mean reported crashes per day")
    ax.set_title("Mean daily crashes by weekday, wet vs dry, Chicago 2023-2024")
    ax.legend()
    fig.tight_layout()
    save_png(fig, "q1_mean_crashes_by_weekday.png")

    print(
        f"Q1: dry days mean {dry.mean():.1f} (n={len(dry)}), wet days mean {wet.mean():.1f} "
        f"(n={len(wet)}), difference {diff:+.1f} crashes/day ({100 * diff / dry.mean():+.1f}%), "
        f"Welch p={welch.pvalue:.3g}, Mann-Whitney p={mwu.pvalue:.3g}"
    )


if __name__ == "__main__":
    main()
