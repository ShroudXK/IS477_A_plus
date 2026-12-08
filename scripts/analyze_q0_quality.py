"""Post-integration data quality assessment of the integrated tables.

This assessment runs after integration and looks at the three integrated tables
(person_level.csv, crash_level.csv, daily.csv) under four headings:
Accuracy, Completeness, Timeliness, Consistency. The earlier assessment in
scripts/Data quality Assessment.py covered the raw files; this one checks what
the cleaning and integration steps produced.

Inputs:  data/integrated/person_level.csv, crash_level.csv, daily.csv,
         cross_table_review.csv
         data/clean/crashes_clean.csv (only for the police notification time,
         which is not carried into the integrated tables)
         data/raw/acquisition_log.json (snapshot download time)
Outputs: results/q0_quality_checks.csv        one row per check
         results/q0_quality_completeness.csv  missing values per column and table

    python scripts/analyze_q0_quality.py
"""
import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INTEGRATED_DIR = PROJECT_ROOT / "data" / "integrated"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUT_DIR = PROJECT_ROOT / "results"

STUDY_START = "2023-01-01"
STUDY_END = "2024-12-31"

INJURY_LABELS = [
    "NO INDICATION OF INJURY", "REPORTED, NOT EVIDENT", "NONINCAPACITATING INJURY",
    "INCAPACITATING INJURY", "FATAL",
]
INJURED_LABELS = INJURY_LABELS[1:]
AGE_GROUPS = ["0-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
# Bounding box of Chicago used in metadata.json (spatialCoverage).
CHICAGO_BOX = {"lat_min": 41.64467, "lat_max": 42.02278, "lon_min": -87.93399, "lon_max": -87.52459}


def read_text(path):
    """Read every column as text. Only empty cells are missing, as in the other scripts."""
    return pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""],
                       low_memory=False)


def num(series):
    return pd.to_numeric(series, errors="coerce")


def flag(series):
    return series.eq("True").fillna(False)


def pct(count, denominator):
    if denominator == 0:
        return ""
    return f"{100 * count / denominator:.2f}"


def save_csv(rows, name):
    path = OUT_DIR / name
    pd.DataFrame(rows).to_csv(path, index=False, lineterminator="\n")
    print(f"Saved {path.relative_to(PROJECT_ROOT).as_posix()}")


def main():
    OUT_DIR.mkdir(exist_ok=True)
    person = read_text(INTEGRATED_DIR / "person_level.csv")
    crash = read_text(INTEGRATED_DIR / "crash_level.csv")
    daily = read_text(INTEGRATED_DIR / "daily.csv")
    review = read_text(INTEGRATED_DIR / "cross_table_review.csv")
    clean_crash = read_text(CLEAN_DIR / "crashes_clean.csv")
    with open(RAW_DIR / "acquisition_log.json", encoding="utf-8") as file:
        acquisition = json.load(file)

    checks = []

    def add(dimension, check_id, table, check, count, denominator, result, handling):
        checks.append({
            "dimension": dimension,
            "check_id": check_id,
            "table": table,
            "check": check,
            "count": int(count),
            "denominator": "" if denominator is None else int(denominator),
            "percent": "" if denominator is None else pct(count, denominator),
            "result": result,
            "handling": handling,
        })

    n_person, n_crash, n_daily = len(person), len(crash), len(daily)

    # Numeric and boolean versions of the columns used below.
    age = num(person["age"])
    person_injured = num(person["injured"])
    invalid_age = flag(person["invalid_age"])
    p_wet = num(person["wet_day"])
    c_wet = num(crash["wet_day"])
    d_wet = num(daily["wet_day"])
    p_trace = flag(person["prcp_trace"])
    c_trace = flag(crash["prcp_trace"])
    d_trace = flag(daily["prcp_trace"])
    has_people = flag(crash["has_people"])

    # =====================================================================
    # ACCURACY: are the values plausible and valid?
    # =====================================================================
    known_age = age.notna()
    out_of_range = known_age & ((age < 0) | (age > 110))
    add("Accuracy", "A1", "person_level",
        "Cleaned age outside 0-110",
        out_of_range.sum(), known_age.sum(),
        f"Cleaned ages range from {int(age.min())} to {int(age.max())}",
        "Cleaning set negative ages and age 0 for non-passengers to missing; no impossible age is left.")

    young_driver = (person["person_type"] == "DRIVER") & age.between(1, 15)
    drivers = person["person_type"] == "DRIVER"
    add("Accuracy", "A2", "person_level",
        "Drivers recorded as age 1-15",
        young_driver.sum(), drivers.sum(),
        "Implausible: in Illinois a driver must be at least 16 (learner's permit from 15)",
        "Kept as recorded because we cannot tell the correct age. They stay in age group 0-17; "
        "excluding them changes the 0-17 injury proportion by less than 0.1 percentage point (see Q3).")

    old_age = age > 100
    add("Accuracy", "A3", "person_level",
        "Age over 100",
        old_age.sum(), known_age.sum(),
        "Unlikely but possible; maximum is 110",
        "Kept as recorded. All fall in age group 65+, so they do not change the age-group results.")

    lat, lon = num(crash["latitude"]), num(crash["longitude"])
    has_coords = lat.notna() & lon.notna()
    # The bounding box in metadata.json is rounded to 5 decimals, so allow a small margin.
    margin = 0.00001
    inside = (lat.between(CHICAGO_BOX["lat_min"] - margin, CHICAGO_BOX["lat_max"] + margin)
              & lon.between(CHICAGO_BOX["lon_min"] - margin, CHICAGO_BOX["lon_max"] + margin))
    outside = has_coords & ~inside
    add("Accuracy", "A4", "crash_level",
        "Coordinates present but outside the Chicago bounding box in metadata.json",
        outside.sum(), has_coords.sum(),
        f"Latitude {lat.min():.5f} to {lat.max():.5f}, longitude {lon.min():.5f} to {lon.max():.5f}",
        "No action needed. The 17 crashes recorded at (0, 0) were set to missing in cleaning and are flagged.")

    parts = ["injuries_fatal", "injuries_incapacitating", "injuries_non_incapacitating",
             "injuries_reported_not_evident"]
    injured_parts = sum(num(crash[c]) for c in parts)
    total = num(crash["injuries_total"])
    comparable = total.notna()
    disagree = comparable & (injured_parts != total)
    add("Accuracy", "A5", "crash_level",
        "injuries_total differs from the sum of its four injury components "
        "(fatal, incapacitating, non-incapacitating, reported not evident)",
        disagree.sum(), comparable.sum(),
        "injuries_total counts injured people only; injuries_no_indication is not part of it",
        "No action needed. The components are internally consistent with injuries_total.")

    bad_labels = person["injury_classification"].notna() & ~person["injury_classification"].isin(INJURY_LABELS)
    add("Accuracy", "A6", "person_level",
        "injury_classification outside the five official categories",
        bad_labels.sum(), n_person,
        "All non-blank values are one of the five official categories",
        "No action needed.")

    speed_zero = num(crash["posted_speed_limit"]) == 0
    add("Accuracy", "A7", "crash_level",
        "Posted speed limit recorded as 0 mph",
        speed_zero.sum(), n_crash,
        "A 0 mph limit is not a real posted limit (for example a parking lot or unknown)",
        "Kept as recorded. No research question uses the speed limit.")

    # =====================================================================
    # COMPLETENESS: are required values present?
    # =====================================================================
    # One row per column of each integrated table.
    completeness = []
    for table_name, table in [("person_level", person), ("crash_level", crash), ("daily", daily)]:
        for column in table.columns:
            missing = int(table[column].isna().sum())
            completeness.append({
                "table": table_name,
                "column": column,
                "rows": len(table),
                "missing": missing,
                "missing_percent": pct(missing, len(table)),
            })

    missing_age = age.isna()
    blank_age = missing_age & ~invalid_age
    add("Completeness", "C1", "person_level",
        "Age missing after cleaning (blank in the source, or invalid and set to missing)",
        missing_age.sum(), n_person,
        f"{int(blank_age.sum()):,} blank in the source + {int(invalid_age.sum()):,} invalid "
        "(1 negative age, 1,965 non-passengers aged 0) set to missing in cleaning",
        "Not imputed. Q3 reports these people as an 'Unknown' age group and leaves them out of the "
        "age-group proportions.")

    unknown_injury = person_injured.isna()
    add("Completeness", "C2", "person_level",
        "injury_classification blank (injured flag blank)",
        unknown_injury.sum(), n_person,
        "Injury status unknown",
        "Not treated as 'not injured'. Injury proportions use only people with a known injury status.")

    no_people = ~has_people
    add("Completeness", "C3", "crash_level",
        "Crashes with no People rows (people counts and injuries_total blank)",
        no_people.sum(), n_crash,
        "The same crashes have blank injuries_total",
        "Kept in crash counts. Their people counts stay blank (unknown), not 0.")

    missing_coords = flag(crash["missing_coordinates"])
    add("Completeness", "C4", "crash_level",
        "Latitude or longitude missing (includes 17 recorded as 0,0)",
        missing_coords.sum(), n_crash,
        "Location unknown",
        "Kept for counts by date and weather. Not used in the research questions, which do not use maps.")

    weather_cols = ["prcp_mm", "wet_day", "tmax_c", "tmin_c", "snow_mm", "snwd_mm"]
    weather_missing = sum(int(t[weather_cols].isna().sum().sum()) for t in [person, crash, daily])
    add("Completeness", "C5", "person_level, crash_level, daily",
        "Weather values missing (precipitation, wet_day, temperatures, snow)",
        weather_missing, n_person + n_crash + n_daily,
        "Every person, crash, and day has O'Hare weather",
        "No action needed.")

    join_keys_missing = (int(person["person_id"].isna().sum()) + int(person["crash_record_id"].isna().sum())
                         + int(crash["crash_record_id"].isna().sum()) + int(daily["date"].isna().sum()))
    add("Completeness", "C6", "person_level, crash_level, daily",
        "Join keys missing (person_id, crash_record_id, date)",
        join_keys_missing, n_person + n_crash + n_daily,
        "All keys present",
        "No action needed.")

    # =====================================================================
    # TIMELINESS: does the data cover the study period, and how current is it?
    # =====================================================================
    crash_time = pd.to_datetime(crash["crash_date"], format="ISO8601")
    crash_day = pd.to_datetime(crash["crash_day"])
    daily_date = pd.to_datetime(daily["date"])
    calendar = pd.date_range(STUDY_START, STUDY_END, freq="D")
    outside_period = ~crash_day.between(STUDY_START, STUDY_END)
    add("Timeliness", "T1", "crash_level",
        "Crashes outside the study period 2023-01-01 to 2024-12-31",
        outside_period.sum(), n_crash,
        f"Crash times from {crash_time.min()} to {crash_time.max()}",
        "No action needed.")

    missing_days = len(set(calendar) - set(daily_date))
    add("Timeliness", "T2", "daily",
        "Calendar days in 2023-2024 missing from the daily table (weather or crash counts)",
        missing_days, len(calendar),
        f"daily has {n_daily} rows, one per day, including 2024-02-29",
        "No action needed.")

    days_without_crashes = int((num(daily["crash_count"]) == 0).sum())
    add("Timeliness", "T3", "daily",
        "Days with no reported crashes",
        days_without_crashes, n_daily,
        "Every day in the period has at least one reported crash",
        "No action needed.")

    snapshot = pd.Timestamp(min(item["downloaded_at_utc"] for item in acquisition)).tz_convert(None)
    days_after_end = (snapshot.normalize() - pd.Timestamp(STUDY_END)).days
    notify = pd.to_datetime(clean_crash["date_police_notified"], format="ISO8601")
    clean_crash_time = pd.to_datetime(clean_crash["crash_date"], format="ISO8601")
    lag_hours = (notify - clean_crash_time).dt.total_seconds() / 3600
    add("Timeliness", "T4", "acquisition log",
        "Days between the end of the study period (2024-12-31) and the snapshot download",
        days_after_end, None,
        f"Snapshot downloaded {snapshot.strftime('%Y-%m-%d %H:%M')} UTC; latest police notification "
        f"in the data {notify.max()}",
        "Acceptable: the snapshot was taken more than 22 months after the study period, and no record "
        "was reported after the download, so late-reported crashes are included. The files are frozen, "
        "so later portal updates do not change our results.")

    add("Timeliness", "T5", "crashes_clean (date_police_notified)",
        "Police notified more than 24 hours after the crash",
        (lag_hours > 24).sum(), n_crash,
        f"More than 30 days later: {int((lag_hours > 720).sum())}; notified in 2025: "
        f"{int((notify >= '2025-01-01').sum())}; notified before the crash: {int((lag_hours < 0).sum())}; "
        f"notified after the snapshot download: {int((notify > snapshot).sum())}",
        "The crash date is used for every date and weather join, not the notification date.")

    person_time = pd.to_datetime(person["person_crash_date"], format="ISO8601")
    official_time = pd.to_datetime(person["crash_date"], format="ISO8601")
    person_day_differs = person_time.dt.normalize() != official_time.dt.normalize()
    add("Timeliness", "T6", "person_level",
        "People whose own timestamp falls on a different calendar day than the official Crashes timestamp",
        person_day_differs.sum(), n_person,
        f"Timestamp differs at all (any time difference): {int((person_time != official_time).sum())} people",
        "Both timestamps are kept. Weather is joined on the official Crashes day (crash_day).")

    # =====================================================================
    # CONSISTENCY: do keys, joins, and derived fields agree?
    # =====================================================================
    dup_person = int(person["person_id"].duplicated().sum())
    dup_crash = int(crash["crash_record_id"].duplicated().sum())
    dup_day = int(daily["date"].duplicated().sum())
    add("Consistency", "S1", "person_level, crash_level, daily",
        "Duplicate keys (person_id, crash_record_id, date)",
        dup_person + dup_crash + dup_day, n_person + n_crash + n_daily,
        f"person_id {dup_person}, crash_record_id {dup_crash}, date {dup_day}",
        "No action needed. The joins did not create duplicate rows.")

    crash_ids = set(crash["crash_record_id"])
    person_ids_in_crash = set(person["crash_record_id"])
    people_matched = person["crash_record_id"].isin(crash_ids)
    crashes_with_people = crash["crash_record_id"].isin(person_ids_in_crash)
    add("Consistency", "S2", "person_level -> crash_level",
        "People matched to a crash on crash_record_id",
        people_matched.sum(), n_person,
        "Many-to-one join",
        "No action needed.")
    add("Consistency", "S3", "crash_level <- person_level",
        "Crashes with at least one People row",
        crashes_with_people.sum(), n_crash,
        f"{int((~crashes_with_people).sum())} crashes have no people",
        "Kept; see C3.")

    weather_days = set(daily["date"])
    crash_has_weather = crash["crash_day"].isin(weather_days)
    person_has_weather = person["crash_day"].isin(weather_days)
    add("Consistency", "S4", "crash_level -> daily",
        "Crashes whose official crash_day has a weather row",
        crash_has_weather.sum(), n_crash,
        "Many-to-one join on crash_day = date",
        "No action needed.")
    add("Consistency", "S5", "person_level -> daily",
        "People whose official crash_day has a weather row",
        person_has_weather.sum(), n_person,
        "Weather comes through the crash's official day",
        "No action needed.")

    # Same weather values on the same day in all three tables.
    day_weather = daily.set_index("date")
    weather_fields = ["prcp_mm", "wet_day", "prcp_trace", "tmax_c", "tmin_c"]
    crash_mismatch = pd.Series(False, index=crash.index)
    person_mismatch = pd.Series(False, index=person.index)
    for field in weather_fields:
        crash_mismatch |= crash[field] != crash["crash_day"].map(day_weather[field])
        person_mismatch |= person[field] != person["crash_day"].map(day_weather[field])
    add("Consistency", "S6", "crash_level, person_level vs daily",
        "Rows whose weather values differ from the daily table for the same day",
        int(crash_mismatch.sum()) + int(person_mismatch.sum()), n_crash + n_person,
        f"Compared {', '.join(weather_fields)}",
        "No action needed. All three tables carry the same O'Hare weather for each day.")

    official_day = crash.set_index("crash_record_id")["crash_day"]
    person_wrong_day = person["crash_day"] != person["crash_record_id"].map(official_day)
    add("Consistency", "S7", "person_level vs crash_level",
        "People whose crash_day differs from their crash's official crash_day",
        person_wrong_day.sum(), n_person,
        "Person weather uses the official Crashes date",
        "No action needed.")

    wet_rules = [
        ("daily", d_wet, num(daily["prcp_mm"]), d_trace, n_daily),
        ("crash_level", c_wet, num(crash["prcp_mm"]), c_trace, n_crash),
        ("person_level", p_wet, num(person["prcp_mm"]), p_trace, n_person),
    ]
    wet_bad = sum(int((w != (prcp > 0).astype(int)).sum()) for _, w, prcp, _, _ in wet_rules)
    trace_wet = sum(int((tr & (w == 1)).sum()) for _, w, _, tr, _ in wet_rules)
    add("Consistency", "S8", "daily, crash_level, person_level",
        "Rows where wet_day does not equal (prcp_mm > 0)",
        wet_bad, n_daily + n_crash + n_person,
        f"Trace days marked wet: {trace_wet}. Wet days in daily: {int((d_wet == 1).sum())} of {n_daily}; "
        f"trace days in daily: {int(d_trace.sum())}",
        "No action needed. A wet day is a day with measured precipitation > 0 mm; trace days are dry.")

    # Daily counts equal the counts from the crash and person tables.
    crashes_per_day = crash.groupby("crash_day").size()
    people_per_day = person.groupby("crash_day").size()
    injured_per_day = person.assign(i=person_injured.eq(1).fillna(False).astype(int)).groupby("crash_day")["i"].sum()
    daily_bad = (
        (num(daily["crash_count"]) != daily["date"].map(crashes_per_day).fillna(0)).sum()
        + (num(daily["person_count"]) != daily["date"].map(people_per_day).fillna(0)).sum()
        + (num(daily["injured_people"]) != daily["date"].map(injured_per_day).fillna(0)).sum()
    )
    add("Consistency", "S9", "daily vs crash_level, person_level",
        "Days where daily crash_count, person_count, or injured_people differs from the crash or person table",
        daily_bad, 3 * n_daily,
        f"Totals: {int(num(daily['crash_count']).sum()):,} crashes, {int(num(daily['person_count']).sum()):,} people",
        "No action needed.")

    # Crash-level people summaries equal the person table.
    per_crash = person.groupby("crash_record_id").agg(
        n=("person_id", "size"),
        inj=("injured", lambda s: int(num(s).eq(1).sum())),
        unk=("injured", lambda s: int(s.isna().sum())),
    )
    crash_people = crash.set_index("crash_record_id")
    with_people = crash_people.loc[crash_people.index.isin(per_crash.index)]
    per_crash = per_crash.loc[with_people.index]
    summary_bad = (
        (num(with_people["person_count"]) != per_crash["n"]).sum()
        + (num(with_people["injured_people"]) != per_crash["inj"]).sum()
        + (num(with_people["unknown_injury_people"]) != per_crash["unk"]).sum()
    )
    add("Consistency", "S10", "crash_level vs person_level",
        "Crashes where person_count, injured_people, or unknown_injury_people differs from the person table",
        summary_bad, 3 * len(with_people),
        "Compared for crashes with people",
        "No action needed.")

    # Derived fields agree with their sources.
    rank = person["injury_classification"].map({label: i for i, label in enumerate(INJURY_LABELS)})
    injured_bad = rank.notna() & (person_injured != (rank > 0).astype(int))
    add("Consistency", "S11", "person_level",
        "injured flag disagrees with injury_classification",
        injured_bad.sum(), int(rank.notna().sum()),
        "injured = 1 for the four injury categories, 0 for NO INDICATION OF INJURY, blank if blank",
        "No action needed.")

    expected_group = pd.cut(age.astype(float), [-1, 17, 24, 34, 44, 54, 64, float("inf")],
                            labels=AGE_GROUPS).astype("string").fillna("Unknown")
    group_bad = expected_group != person["age_group"]
    add("Consistency", "S12", "person_level",
        "age_group does not match the cleaned age",
        group_bad.sum(), n_person,
        "age_group: 0-17, 18-24, 25-34, 35-44, 45-54, 55-64, 65+, Unknown",
        "No action needed.")

    dow = crash_day.dt.day_of_week  # Monday = 0 ... Sunday = 6
    chicago_dow = ((dow + 1) % 7) + 1  # Chicago coding: Sunday = 1 ... Saturday = 7
    dow_bad = num(crash["crash_day_of_week"]) != chicago_dow
    hour_bad = num(crash["crash_hour"]) != crash_time.dt.hour
    month_bad = num(crash["crash_month"]) != crash_day.dt.month
    day_bad = crash["crash_day"] != crash["crash_date"].str[:10]
    add("Consistency", "S13", "crash_level",
        "crash_day, crash_hour, crash_day_of_week, or crash_month differs from crash_date",
        int(day_bad.sum()) + int(hour_bad.sum()) + int(dow_bad.sum()) + int(month_bad.sum()), 4 * n_crash,
        "crash_day_of_week uses the Chicago coding Sunday = 1 to Saturday = 7",
        "No action needed.")

    # Cross-table disagreements already flagged by integration.
    cross = [
        ("date_mismatch", "S14", "Crashes where the People timestamp differs from the Crashes timestamp (X2)",
         "Both timestamps are kept; weather uses the official Crashes day."),
        ("injury_total_mismatch", "S15", "Crashes where injuries_total differs from the number of injured people (X3)",
         "Both values are kept and listed in cross_table_review.csv. Neither file corrects the other."),
        ("severity_mismatch", "S16", "Crashes where most_severe_injury differs from the most severe person (X4)",
         "Both values are kept and listed in cross_table_review.csv."),
        ("severity_blank_with_people", "S17", "Crashes with people listed but blank most_severe_injury (X4)",
         "Kept as blank and listed in cross_table_review.csv."),
        ("has_unknown_injury", "S18", "Crashes with at least one person whose injury is unknown (X5)",
         "Only known injuries are counted; unknown is not treated as 'not injured'."),
    ]
    for column, check_id, label, handling in cross:
        in_crash = int(flag(crash[column]).sum())
        in_review = int(flag(review[column]).sum())
        add("Consistency", check_id, "crash_level",
            label, in_crash, n_crash,
            f"cross_table_review.csv lists {in_review}",
            handling)

    no_injury_type = ((crash["crash_type"] == "NO INJURY / DRIVE AWAY")
                      & crash["most_severe_injury"].isin(INJURED_LABELS))
    add("Consistency", "S19", "crash_level",
        "crash_type is NO INJURY / DRIVE AWAY but most_severe_injury is an injury category",
        no_injury_type.sum(), n_crash,
        "These 5 crashes list 1 injured person each (injuries_total = 1), so crash_type disagrees with the injury fields",
        "Kept as recorded. Injury analyses use the person-level injury_classification.")

    rain_types = ["RAIN", "SNOW", "FREEZING RAIN/DRIZZLE", "SLEET/HAIL", "BLOWING SNOW"]
    officer_rain = crash["weather_condition"].isin(rain_types)
    rain_on_dry = officer_rain & (c_wet == 0)
    add("Consistency", "S20", "crash_level",
        "Officer recorded precipitation-type weather (rain, snow, freezing rain, sleet/hail, blowing snow) "
        "but the O'Hare day is dry (wet_day = 0)",
        rain_on_dry.sum(), officer_rain.sum(),
        f"Of these, {int((rain_on_dry & c_trace).sum()):,} are O'Hare trace days",
        "Expected: the officer records the weather at the crash time and place, while O'Hare gives one "
        "daily total for the city. Neither value is changed; the wet-day definition uses O'Hare prcp_mm.")

    officer_clear = crash["weather_condition"] == "CLEAR"
    clear_on_wet = officer_clear & (c_wet == 1)
    add("Consistency", "S21", "crash_level",
        "Officer recorded CLEAR weather but the O'Hare day is wet (wet_day = 1)",
        clear_on_wet.sum(), officer_clear.sum(),
        "Daily precipitation can fall at other hours of the day",
        "Expected for the same reason as S20. Neither value is changed.")

    order = {"Accuracy": 0, "Completeness": 1, "Timeliness": 2, "Consistency": 3}
    def sort_key(row):
        check_id = row["check_id"]
        return (order[row["dimension"]], check_id[0], int(check_id[1:]))

    checks = sorted(checks, key=sort_key)
    save_csv(checks, "q0_quality_checks.csv")
    save_csv(completeness, "q0_quality_completeness.csv")

    for dimension in order:
        rows = [r for r in checks if r["dimension"] == dimension]
        print(f"\n{dimension}")
        for r in rows:
            share = f" / {r['denominator']:,} ({r['percent']}%)" if r["denominator"] != "" else ""
            print(f"  {r['check_id']}: {r['check']}: {r['count']:,}{share} - {r['result']}")


if __name__ == "__main__":
    main()
