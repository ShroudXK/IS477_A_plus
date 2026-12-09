from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # no screen needed; same backend on every OS
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "integrated" / "person_level.csv"
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

def wilson_interval(k, n, z=1.959964):
    p = k / n
    denominator = 1 + z**2 / n

    center = (p + z**2 / (2 * n)) / denominator
    margin = (
        z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
        / denominator)
    return center - margin, center + margin

def main():
    df = pd.read_csv(DATA, low_memory=False)

    type_mapping = {
        "DRIVER": "Drivers",
        "PASSENGER": "Passengers",
        "PEDESTRIAN": "Pedestrians",
        "BICYCLE": "Cyclists"}

    order = list(type_mapping.values())

    df["road_user_type"] = df["person_type"].map(type_mapping)

    selected = df[df["road_user_type"].notna()].copy()
    valid = selected[selected["injured"].isin([0, 1])].copy()

    summary = (
        valid.groupby("road_user_type")["injured"]
        .agg(total="count", injured="sum")
        .reindex(order)
        .reset_index())

    summary["injured"] = summary["injured"].astype(int)
    summary["not_injured"] = summary["total"] - summary["injured"]
    summary["injury_proportion"] = summary["injured"] / summary["total"]
    summary["injury_percentage"] = summary["injury_proportion"] * 100

    intervals = [
        wilson_interval(k, n)
        for k, n in zip(summary["injured"], summary["total"])]

    summary["ci_lower"] = [lower for lower, upper in intervals]
    summary["ci_upper"] = [upper for lower, upper in intervals]
    
    summary.to_csv(
        RESULTS / "q2_by_road_user.csv",
        index=False,
        float_format="%.6f",
        lineterminator="\n")

    coverage = pd.DataFrame({
        "category": [
            "All people",
            "Other road user types",
            "People in four road user types",
            "Unknown injury status in four types",
            "People included in analysis"],
        "count": [
            len(df),
            len(df) - len(selected),
            len(selected),
            len(selected) - len(valid),
            len(valid)]})

    coverage.to_csv(
        RESULTS / "q2_coverage.csv",
        index=False,
        lineterminator="\n")

    contingency = summary[["injured", "not_injured"]].to_numpy()

    chi2, p_value, dof, expected = chi2_contingency(contingency)

    n = contingency.sum()
    rows, cols = contingency.shape

    cramers_v = np.sqrt(
        chi2 / (n * min(rows - 1, cols - 1)))

    tests = pd.DataFrame({
        "test": ["Chi-square test"],
        "chi_square": [chi2],
        "degrees_of_freedom": [dof],
        "p_value": [p_value],
        "cramers_v": [cramers_v],
        "sample_size": [n]})
    
    tests.to_csv(
        RESULTS / "q2_tests.csv",
        index=False,
        lineterminator="\n")

    percentages = summary["injury_percentage"].to_numpy()

    lower_error = percentages - summary["ci_lower"].to_numpy() * 100
    upper_error = summary["ci_upper"].to_numpy() * 100 - percentages

    overall = valid["injured"].mean() * 100

    fig, ax = plt.subplots(figsize=(9, 6))

    bars = ax.bar(
        summary["road_user_type"],
        percentages,
        color="#438FBA",
        yerr=[lower_error, upper_error],
        capsize=4,
        edgecolor="none")

    ax.axhline(
        overall,
        color="#D26932",
        linestyle="--",
        linewidth=1.5,
        label=f"Overall (four types): {overall:.1f}%")

    for bar, percentage, error in zip(
        bars, percentages, upper_error):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            percentage + error + 1,
            f"{percentage:.1f}%",
            ha="center",
            fontsize=10)

    ax.set_xticks(range(len(summary)))
    ax.set_xticklabels([
        f"{row.road_user_type}\n(n={row.total:,})"
        for row in summary.itertuples()])

    ax.set_title(
        "Proportion of injured people by road user type\n"
        "Chicago reported crashes, 2023-2024 "
        "(bars: 95% Wilson intervals)")

    ax.set_ylabel(
        "Injured people (% of people with known injury status)")

    ax.set_ylim(0, 105)
    ax.legend(loc="upper left")

    fig.tight_layout()

    # Same settings as the Q1 and Q3 figures, so the PNG is identical on every rerun.
    fig.savefig(
        RESULTS / "q2_injury_proportion_by_road_user.png",
        dpi=120,
        metadata={"Software": None})

    plt.close(fig)

    print("\nQ2: Injury proportions by road user type")
    print(summary.to_string(index=False))

    print("\nData coverage:")
    print(coverage.to_string(index=False))

    print("\nStatistical test:")
    print(tests.to_string(index=False))

    print(f"\nOverall injury proportion: {overall:.2f}%")
    print(f"Chi-square: {chi2:.2f}")
    print(f"Degrees of freedom: {dof}")
    print(f"p-value: {p_value:.6e}")
    print(f"Cramer's V: {cramers_v:.4f}")

    print("\nQ2 analysis finished.")
    print("Results saved in results/")

if __name__ == "__main__":
    main()
