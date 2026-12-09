"""Compare person-level injury proportions on wet and dry crash days."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "integrated" / "person_level.csv"
RESULTS = ROOT / "results"
TYPES = {
    "DRIVER": "Drivers",
    "PASSENGER": "Passengers",
    "PEDESTRIAN": "Pedestrians",
    "BICYCLE": "Cyclists",
}
GROUPS = pd.MultiIndex.from_product(
    [list(TYPES.values()), [0, 1]], names=["road_user_type", "wet_day"]
)


def holm(p_values):
    """Adjust the four individual comparisons as a single family."""
    order = np.argsort(p_values)
    ranked = np.asarray(p_values)[order]
    adjusted = np.empty_like(ranked)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(
        ranked * np.arange(len(ranked), 0, -1)
    ))
    return adjusted


def compare(people, scenario):
    # Eight cells: two weather conditions for each road user type.
    daily = people.groupby(["crash_day", "road_user_type", "wet_day"])["injured"]
    totals = daily.size().unstack([1, 2], fill_value=0).reindex(columns=GROUPS, fill_value=0)
    injured = daily.sum().unstack([1, 2], fill_value=0).reindex(columns=GROUPS, fill_value=0)
    n, k = totals.sum().to_numpy(), injured.sum().to_numpy()
    days = len(totals)
    if (n == 0).any() or days < 2:
        raise ValueError("Q4 needs both weather conditions for each road user type.")
    rate = k / n

    # Cluster sandwich covariance for a saturated linear probability model.
    # Each day contributes one residual score per cell, keeping people from
    # the same crash or day together and preserving cross-type covariance.
    scores = (injured.to_numpy() - totals.to_numpy() * rate) / n
    cov = scores.T @ scores * (days / (days - 1)) * ((n.sum() - 1) / (n.sum() - len(n)))
    contrast = np.kron(np.eye(len(TYPES)), [-1, 1])
    delta = contrast @ rate
    delta_cov = contrast @ cov @ contrast.T
    se = np.sqrt(np.diag(delta_cov))
    cutoff = stats.t.ppf(0.975, days - 1)
    p_values = 2 * stats.t.sf(np.abs(delta / se), days - 1)

    table = pd.DataFrame({
        "scenario": scenario,
        "road_user_type": list(TYPES.values()),
        "dry_known": n[::2], "dry_injured": k[::2].astype(int), "dry_pct": rate[::2] * 100,
        "wet_known": n[1::2], "wet_injured": k[1::2].astype(int), "wet_pct": rate[1::2] * 100,
        "wet_minus_dry_pp": delta * 100,
        "ci_low_pp": (delta - cutoff * se) * 100,
        "ci_high_pp": (delta + cutoff * se) * 100,
        "p_value": p_values,
        "p_holm": holm(p_values),
    })
    tests = []
    for label, matrix in [
        ("All four wet-dry differences are zero", np.eye(len(TYPES))),
        ("Wet-dry differences are equal across types", np.eye(len(TYPES))[1:] - np.eye(len(TYPES))[0]),
    ]:
        values = matrix @ delta
        variance = matrix @ delta_cov @ matrix.T
        df = len(matrix)
        f_stat = (values @ np.linalg.solve(variance, values)) / df
        tests.append({
            "scenario": scenario, "null_hypothesis": label, "f_statistic": f_stat,
            "df_num": df, "df_denom": days - 1, "p_value": stats.f.sf(f_stat, df, days - 1),
            "known_injury_people": int(n.sum()), "crash_days": days,
        })
    return table, pd.DataFrame(tests)


def plot(table):
    fig, (rates, gaps) = plt.subplots(
        ncols=2, figsize=(10, 4.3), sharey=True, gridspec_kw={"width_ratios": [1.25, 1]}
    )
    y = np.arange(len(table))
    rates.scatter(table["dry_pct"], y - 0.12, color="#A75124", label="Dry")
    rates.scatter(table["wet_pct"], y + 0.12, color="#176B9C", label="Wet")
    rates.set(yticks=y, yticklabels=table["road_user_type"], xlim=(0, 100),
              xlabel="Injured among people with known status (%)", title="Injury proportions")
    rates.invert_yaxis()
    rates.legend(loc="upper center")
    diff = table["wet_minus_dry_pp"]
    gaps.axvline(0, color="#666666", linestyle="--", linewidth=1)
    gaps.errorbar(diff, y, xerr=[diff - table["ci_low_pp"], table["ci_high_pp"] - diff],
                  fmt="o", color="#176B9C", capsize=4)
    gaps.set(xlabel="Wet minus dry (percentage points)", title="Difference and 95% CI")
    for ax in (rates, gaps):
        ax.grid(axis="x", alpha=0.2)
        ax.set_axisbelow(True)
    fig.suptitle("Injuries in reported Chicago crashes on wet and dry days, 2023–2024")
    fig.tight_layout()
    # Same settings as the Q1 and Q3 figures, so the PNG is identical on every rerun.
    fig.savefig(RESULTS / "q4_injury_proportions_wet_dry.png", dpi=120, metadata={"Software": None})
    plt.close(fig)


def main():
    people = pd.read_csv(DATA, usecols=["person_type", "injured", "crash_day", "wet_day", "prcp_trace"])
    people["road_user_type"] = people["person_type"].map(TYPES)
    selected = people.loc[people["road_user_type"].notna()]
    known = selected.loc[selected["injured"].isin([0, 1])]
    if (known["crash_day"].isna().any() or not known["wet_day"].isin([0, 1]).all()
            or not known["prcp_trace"].isin([True, False]).all()
            or (known["prcp_trace"] & known["wet_day"].eq(1)).any()
            or known.groupby("crash_day")["wet_day"].nunique().gt(1).any()):
        raise ValueError("Q4 input contains missing or inconsistent daily weather.")
    primary, main_tests = compare(known, "trace_counted_as_dry")
    sensitivity, trace_tests = compare(known.loc[~known["prcp_trace"]], "trace_excluded")
    coverage = pd.DataFrame({
        "category": ["All people", "Other road user types", "Unknown injury in four types",
                     "Included in primary analysis", "Included in trace exclusion analysis"],
        "people": [len(people), len(people) - len(selected), len(selected) - len(known),
                   len(known), int((~known["prcp_trace"]).sum())],
    })
    RESULTS.mkdir(parents=True, exist_ok=True)
    for filename, table in [
        ("q4_by_road_user_and_weather.csv", pd.concat([primary, sensitivity], ignore_index=True)),
        ("q4_tests.csv", pd.concat([main_tests, trace_tests], ignore_index=True)),
        ("q4_coverage.csv", coverage),
    ]:
        table.to_csv(RESULTS / filename, index=False, float_format="%.6g", lineterminator="\n")
    plot(primary)
    print(primary.to_string(index=False))
    print(main_tests.to_string(index=False))


if __name__ == "__main__":
    main()
