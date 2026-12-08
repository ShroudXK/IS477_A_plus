"""Q3: How does the proportion of injured people vary across age groups among
people involved in reported crashes?

Input:  data/integrated/person_level.csv (one row per person)
        data/clean/crashes_clean.csv (only for hit_and_run_i, used to describe
        why age is missing)
Output: results/q3_*.csv and results/q3_*.png

Definitions:
- Injured: injury_classification is REPORTED, NOT EVIDENT; NONINCAPACITATING
  INJURY; INCAPACITATING INJURY; or FATAL (the existing `injured` column = 1).
  NO INDICATION OF INJURY means not injured (`injured` = 0). A blank
  injury_classification means unknown; those people are left out of the
  proportions (not counted as "not injured").
- Age groups: the existing `age_group` column from cleaning: 0-17, 18-24,
  25-34, 35-44, 45-54, 55-64, 65+. People whose age is missing after cleaning
  (blank in the source, or invalid and set to missing) are in "Unknown".
  They are counted and reported, but left out of the age-group proportions.

    python scripts/analyze_q3.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no screen needed; same backend on every OS
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PERSON_LEVEL = PROJECT_ROOT / "data" / "integrated" / "person_level.csv"
CRASHES_CLEAN = PROJECT_ROOT / "data" / "clean" / "crashes_clean.csv"
OUT_DIR = PROJECT_ROOT / "results"

# Fixed settings so the PNG files do not carry a version string or a date.
PNG_METADATA = {"Software": None}
plt.rcParams.update({"font.family": "DejaVu Sans"})

AGE_GROUPS = ["0-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
UNKNOWN = "Unknown"
PERSON_TYPES = ["DRIVER", "PASSENGER", "PEDESTRIAN", "BICYCLE", "OTHER"]
Z_95 = float(stats.norm.ppf(0.975))


def read_text(path, columns):
    """Read selected columns as text. Only empty cells are missing."""
    return pd.read_csv(path, usecols=columns, dtype="string",
                       keep_default_na=False, na_values=[""], low_memory=False)


def fmt(value, digits=4):
    """Write numbers the same way on every OS (fixed rounding, no -0.0)."""
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    value = round(float(value), digits)
    return f"{value + 0.0:.{digits}f}"


def fmt_p(log_p):
    """Format a p-value from its natural log, because very small p-values underflow to 0.
    Keeps 4 significant digits; below 1e-300 it is written as '<1e-300'."""
    if log_p < np.log(1e-300):
        return "<1e-300"
    log10_p = log_p / np.log(10)
    exponent = int(np.floor(log10_p))
    mantissa = 10 ** (log10_p - exponent)
    if round(mantissa, 3) >= 10:
        mantissa, exponent = mantissa / 10, exponent + 1
    if exponent >= -4:
        return f"{10 ** log10_p:.4g}"
    return f"{mantissa:.3f}e{exponent}"


def wilson(injured, n):
    """95% Wilson score interval for a proportion."""
    p = injured / n
    denominator = 1 + Z_95**2 / n
    centre = (p + Z_95**2 / (2 * n)) / denominator
    half = Z_95 * np.sqrt(p * (1 - p) / n + Z_95**2 / (4 * n**2)) / denominator
    return centre - half, centre + half


def save_csv(rows, name):
    path = OUT_DIR / name
    pd.DataFrame(rows).to_csv(path, index=False, lineterminator="\n")
    print(f"Saved {path.relative_to(PROJECT_ROOT).as_posix()}")


def save_png(fig, name):
    path = OUT_DIR / name
    fig.savefig(path, dpi=120, metadata=PNG_METADATA)
    plt.close(fig)
    print(f"Saved {path.relative_to(PROJECT_ROOT).as_posix()}")


def injury_row(label, group):
    """Counts and injury proportion for one group of people."""
    people = len(group)
    unknown_injury = int(group["injured"].isna().sum())
    known = people - unknown_injury
    injured = int((group["injured"] == 1).sum())
    low, high = wilson(injured, known)
    return {
        "age_group": label,
        "people": people,
        "unknown_injury": unknown_injury,
        "known_injury": known,
        "injured": injured,
        "not_injured": known - injured,
        "injury_proportion": fmt(injured / known),
        "ci_low_95": fmt(low),
        "ci_high_95": fmt(high),
    }


def chi_square(table):
    """Chi-square test of independence; returns chi2, dof, log(p), Cramer's V."""
    chi2, _, dof, _ = stats.chi2_contingency(table, correction=False)
    log_p = float(stats.chi2.logsf(chi2, dof))
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    return float(chi2), int(dof), log_p, float(v)


def main():
    OUT_DIR.mkdir(exist_ok=True)
    person = read_text(PERSON_LEVEL, ["crash_record_id", "person_type", "age",
                                      "invalid_age", "age_group", "injured"])
    person["age"] = pd.to_numeric(person["age"])
    person["injured"] = pd.to_numeric(person["injured"])
    person["invalid_age"] = person["invalid_age"] == "True"
    assert len(person) == 491892, f"expected 491,892 people, found {len(person)}"

    # Person type: the two small non-motor categories are grouped as OTHER.
    person["person_type_group"] = person["person_type"].where(
        person["person_type"].isin(["DRIVER", "PASSENGER", "PEDESTRIAN", "BICYCLE"]), "OTHER")

    known_age = person["age"].notna()
    known_injury = person["injured"].notna()
    analysis = person[known_age & known_injury]

    # 1. Injury proportion by age group (Unknown listed last, for reference only).
    rows = [injury_row(g, person[person["age_group"] == g]) for g in AGE_GROUPS]
    unknown_row = injury_row(UNKNOWN, person[person["age_group"] == UNKNOWN])
    all_row = injury_row("All people", person)
    assert sum(r["people"] for r in rows) + unknown_row["people"] == len(person)
    save_csv(rows + [unknown_row, all_row], "q3_by_age_group.csv")

    # 2. Missing and invalid ages: how many, and how they differ.
    crashes = read_text(CRASHES_CLEAN, ["crash_record_id", "hit_and_run_i"])
    person = person.merge(crashes, on="crash_record_id", how="left", validate="many_to_one")
    status = pd.Series("Known age", index=person.index)
    status[~known_age & ~person["invalid_age"]] = "Missing age (blank in source)"
    status[person["invalid_age"]] = "Invalid age (set to missing in cleaning)"
    person["age_status"] = status
    coverage = []
    for label in ["Known age", "Missing age (blank in source)",
                  "Invalid age (set to missing in cleaning)"]:
        group = person[person["age_status"] == label]
        known = group[group["injured"].notna()]
        injured = int((known["injured"] == 1).sum())
        coverage.append({
            "age_status": label,
            "people": len(group),
            "share_of_people_percent": fmt(100 * len(group) / len(person), 2),
            "unknown_injury": int(group["injured"].isna().sum()),
            "known_injury": len(known),
            "injured": injured,
            "injury_proportion": fmt(injured / len(known)),
            "hit_and_run_percent": fmt(100 * group["hit_and_run_i"].eq("Y").sum() / len(group), 2),
        })
    assert sum(r["people"] for r in coverage) == len(person)
    save_csv(coverage, "q3_age_coverage.csv")

    # 3. Age group by person type, to see whether the mix of roadway users
    #    explains the age pattern. Also a person-type standardized proportion:
    #    each age group's person-type rates weighted by the overall person-type mix.
    mix_base = analysis["person_type_group"].value_counts(normalize=True)
    by_type = []
    standardized = {}
    for g in AGE_GROUPS:
        group = analysis[analysis["age_group"] == g]
        std = 0.0
        for pt in PERSON_TYPES:
            sub = group[group["person_type_group"] == pt]
            injured = int((sub["injured"] == 1).sum())
            rate = injured / len(sub)
            std += float(mix_base[pt]) * rate
            by_type.append({
                "age_group": g,
                "person_type": pt,
                "known_injury": len(sub),
                "injured": injured,
                "injury_proportion": fmt(rate),
                "share_of_age_group": fmt(len(sub) / len(group)),
            })
        standardized[g] = std
    save_csv(by_type, "q3_by_age_and_person_type.csv")

    # 4. Tests.
    table = pd.crosstab(analysis["age_group"], analysis["injured"]).loc[AGE_GROUPS]
    chi2, dof, log_p, v = chi_square(table)
    drivers = analysis[analysis["person_type"] == "DRIVER"]
    d_chi2, d_dof, d_log_p, d_v = chi_square(
        pd.crosstab(drivers["age_group"], drivers["injured"]).loc[AGE_GROUPS])
    # Known vs unknown age, among people with a known injury status.
    age_known = person.loc[known_injury, "age"].notna()
    u_chi2, u_dof, u_log_p, _ = chi_square(pd.crosstab(age_known,
                                                   person.loc[known_injury, "injured"]))
    # Sensitivity: drivers recorded as age 1-15 are implausible (see quality check A2).
    young_drivers = (analysis["person_type"] == "DRIVER") & (analysis["age"] <= 15)
    young = analysis[(analysis["age_group"] == "0-17") & ~young_drivers]
    tests = [
        {"measure": "people_in_analysis_known_age_and_known_injury",
         "value": str(len(analysis)), "p_value": ""},
        {"measure": "chi_square_age_group_by_injured", "value": fmt(chi2), "p_value": fmt_p(log_p)},
        {"measure": "chi_square_degrees_of_freedom", "value": str(dof), "p_value": ""},
        {"measure": "cramers_v_age_group_by_injured", "value": fmt(v), "p_value": ""},
        {"measure": "chi_square_age_group_by_injured_drivers_only",
         "value": fmt(d_chi2), "p_value": fmt_p(d_log_p)},
        {"measure": "cramers_v_age_group_by_injured_drivers_only", "value": fmt(d_v), "p_value": ""},
        {"measure": "chi_square_known_vs_unknown_age_by_injured",
         "value": fmt(u_chi2), "p_value": fmt_p(u_log_p)},
        {"measure": "sensitivity_0_17_proportion_excluding_drivers_aged_1_15",
         "value": fmt((young["injured"] == 1).mean()), "p_value": ""},
        {"measure": "sensitivity_drivers_aged_1_15_excluded",
         "value": str(int(young_drivers.sum())), "p_value": ""},
    ]
    for g in AGE_GROUPS:
        tests.append({"measure": f"standardized_injury_proportion_{g}",
                      "value": fmt(standardized[g]), "p_value": ""})
    save_csv(tests, "q3_tests.csv")

    # 5. Figure: injury proportion by age group with 95% Wilson intervals.
    proportions = np.array([float(r["injury_proportion"]) for r in rows])
    lows = np.array([float(r["ci_low_95"]) for r in rows])
    highs = np.array([float(r["ci_high_95"]) for r in rows])
    overall = float(injury_row("a", analysis)["injury_proportion"])
    x = np.arange(len(AGE_GROUPS))
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.bar(x, proportions * 100, color="#4292c6", width=0.65)
    ax.errorbar(x, proportions * 100, yerr=[(proportions - lows) * 100, (highs - proportions) * 100],
                fmt="none", ecolor="black", capsize=4)
    ax.axhline(overall * 100, color="#d94801", linestyle="--",
               label=f"All known ages: {overall * 100:.1f}%")
    for i, r in enumerate(rows):
        ax.text(i, highs[i] * 100 + 0.4, f"{proportions[i] * 100:.1f}%", ha="center", fontsize=9)
    ax.set_xticks(x, [f"{g}\n(n={r['known_injury']:,})" for g, r in zip(AGE_GROUPS, rows)])
    ax.set_ylabel("Injured people (% of people with known injury status)")
    ax.set_ylim(0, 22)
    ax.set_title("Proportion of injured people by age group\n"
                 "Chicago reported crashes, 2023-2024 (bars: 95% Wilson intervals)")
    ax.legend(loc="upper right")
    fig.tight_layout()
    save_png(fig, "q3_injury_proportion_by_age_group.png")

    print(
        "Q3: injury proportion by age group: "
        + ", ".join(f"{g} {float(r['injury_proportion']) * 100:.1f}%" for g, r in zip(AGE_GROUPS, rows))
        + f"; Unknown age {float(unknown_row['injury_proportion']) * 100:.1f}% "
        + f"({unknown_row['people']:,} people); chi-square p={fmt_p(log_p)}"
    )


if __name__ == "__main__":
    main()
