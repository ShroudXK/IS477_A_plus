# Chicago Traffic Safety: Weather, Crash Frequency, and Injury Patterns

This is the public repository for our IS 477 group project.
## Contributors

- **Eric Xu:** Continued data cleaning, integrated the datasets, built the [workflow runner](scripts/run_all.py), and led [Q1](scripts/analyze_q1.py).
- **Jacob Lee:** Led the initial [data cleaning](scripts/clean_data.py) and the [Q2 analysis](scripts/analyze_q2.py) of injuries by road user type.
- **Yifei Zhang:** Led the [raw data quality assessment](scripts/assess_raw_quality.py), checked the [integrated data](scripts/analyze_q0_quality.py), and led the [Q3 analysis](scripts/analyze_q3.py) of injuries by age group.
- **Jiacheng Lin:** Led Q4, comparing injury proportions by road user type on wet and dry days, and brought the team's methods and findings together in the final report.

## Summary

This project examines how daily precipitation is associated with reported traffic crashes and injuries in Chicago in 2023 and 2024. We wanted to answer two questions that are easy to confuse: whether more crashes are reported on days with precipitation, and whether people involved in those crashes are more likely to be injured. The first question counts reported crashes per calendar day. The second looks at the share of recorded crash participants who were injured. We also compared injury proportions across road user types and age groups to understand who was most often injured among people already involved in a reported crash.

We combined two Chicago Data Portal datasets, Traffic Crashes – Crashes and Traffic Crashes – People, with NOAA daily weather observations from O'Hare International Airport. Our fixed snapshot contains 222,810 crash records and 491,892 person records. The weather data cover all 731 days in the study period. We linked people to crashes by crash ID and assigned weather using the official crash date. A day was classified as wet if O'Hare recorded measurable precipitation. In the main analysis, the 79 days with only trace precipitation counted as dry. Keeping the trace flag allowed us to check whether that choice affected the results.

Chicago averaged 314.3 reported crashes per day on wet days and 299.5 on dry days, a difference of about 15 crashes per day. Among people involved in reported crashes, injury proportions varied substantially by road user type. Pedestrians had the highest injury proportion at 87.7%, followed by cyclists at 72.1%, passengers at 13.9%, and drivers at 7.0%. Drivers still had the highest number of injured people because they were by far the largest group. Counts and proportions therefore answer different questions: one describes how many people were injured, and the other describes how common injury was within a group.

Among people with a known age, the injury proportion was highest for those under 18 at 18.7%. Younger crash participants were more often passengers, which explained part of the age pattern. When the analysis used a common mix of road user types across age groups, the estimated injury proportion for those under 18 dropped to 13.9%. Nearly 30% of people did not have a usable age, so the age comparisons describe participants whose age was available.

The ranking by road user type stayed the same on wet and dry days. The Q4 analysis found no clear evidence of a wet versus dry difference in injury proportions across the four groups (joint p = 0.202). Excluding trace days did not change that conclusion. Cyclists had the largest estimated difference, at 2.02 percentage points lower on wet days, but also the widest confidence interval. The cyclist result therefore remains uncertain.

Together, these findings show why daily crash frequency and injury proportions among crash participants should be reported separately. More crashes were reported on wet days, but that did not translate into a clear difference in the share of recorded crash participants who were injured within each road user group. The results describe reported crashes and use weather from one station. They cannot establish what caused a crash or estimate how precipitation changes injury risk per trip.

## Research questions

1. **Primary question:** How does the average daily number of reported traffic crashes in Chicago differ between days with and without precipitation?

2. **Supporting question:** Among people involved in reported crashes, how does the proportion sustaining injuries differ among drivers, passengers, pedestrians, and cyclists?

3. **Supporting question:** How does the proportion of injured people vary across age groups among those involved in reported crashes?

4. **Supporting question:** Do injury proportions for different roadway user types vary between days with and without precipitation?

## Data Profile

We use three complementary datasets. The Chicago crash and people records are joined by crash ID. Daily weather is then joined by date.

| Dataset | Source | Link |
| --- | --- | --- |
| Chicago Traffic Crashes — Crashes (`85ca-t3if`) | Chicago Data Portal; City of Chicago / Chicago Police Department | [Crashes dataset](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data) |
| Chicago Traffic Crashes — People (`u6pd-qa9d`) | Chicago Data Portal; City of Chicago / Chicago Police Department | [People dataset](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d) |
| NOAA GHCN-Daily, Chicago O'Hare (`USW00094846`) | NOAA National Centers for Environmental Information | [DOI 10.7289/V5D21VHZ](https://doi.org/10.7289/V5D21VHZ); [station page](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00094846/detail); [daily summaries CSV](https://www.ncei.noaa.gov/data/daily-summaries/access/USW00094846.csv) |

The **Crashes** dataset has one row per reported crash. It includes a crash ID, the reported crash date and time, location, officer-reported road and weather conditions, and crash-level injury totals. We use the official crash date to count reported crashes by day for Q1 and to link crashes to the NOAA weather records.

The **People** dataset has one row per recorded crash participant. It includes a person ID, the associated crash ID, road user type, age, and injury classification. We use these records to compare injury proportions by road user type in Q2, by age in Q3, and by road user type and precipitation in Q4. Joining by crash ID lets us assign each person the same weather classification as their crash.

The **NOAA** dataset has one row per station and date. We use the O'Hare station's daily precipitation measurements and retain the flag for trace precipitation. The source file also contains temperature, snowfall, and snow depth. This project uses the 731 observations from 2023 and 2024. Weather is joined by calendar date, so it describes daily conditions at O'Hare rather than conditions at a specific crash location.

The raw files are downloaded into `data/raw/` from the frozen Box snapshot described below. The [cleaning script](scripts/clean_data.py) writes cleaned files to `data/clean/`, and the [integration script](scripts/integrate_data.py) creates the person, crash, and daily tables in `data/integrated/`. The [data dictionary](data_dictionary.md) documents the fields and units. We report aggregate findings rather than highlighting individual crash participants. The source terms and attribution requirements are documented in [DATA_LICENSE.md](DATA_LICENSE.md).

**Ethics, privacy, and bias.** The People records are public and have no names. The raw and cleaned People files still contain sex, age, city, and ZIP code, and the integrated person table keeps sex and age. We do not use these fields to identify anyone, and the README and results report only grouped counts and proportions. We follow the City of Chicago terms (see [DATA_LICENSE.md](DATA_LICENSE.md)) and do not claim any official status. The data have three limits that affect how the results should be read. They include only crashes reported to the police, so they are not every crash or every road user. The weather comes from one station, so it describes the whole city only roughly. There is no measure of how many people travel in each weather condition, so we describe associations and not risk or causes.

## Data snapshot and access

The Chicago crash and people datasets are updated daily on the Chicago Data Portal, and the NOAA file is also updated regularly. To keep our results reproducible, we froze one snapshot of all three raw files and use it as the fixed input for the whole workflow. Re-downloading from the live sources later may give different rows and different checksums.

| File | Downloaded (UTC) | Query | Rows | SHA-256 |
| --- | --- | --- | --- | --- |
| `crashes_2023_2024.csv` | 2026-11-16 18:15 | `crash_date` from 2023-01-01 to 2024-12-31 | 222,810 | `0e5fa1cc…023490` |
| `people_2023_2024.csv` | 2026-11-16 18:19 | `crash_date` from 2023-01-01 to 2024-12-31 | 491,892 | `85157f9c…6a39fdf` |
| `noaa_usw00094846.csv` | 2026-11-16 18:19 | full station file | 29,249 | `b271731e…c3adcf` |

The full checksums are in [`data/raw/checksums.sha256`](data/raw/checksums.sha256), and the source URL, query, time, and row count for each file are in [`data/raw/acquisition_log.json`](data/raw/acquisition_log.json).

**Where the files are.** All three raw CSV files, including the NOAA file, are stored in a shared Box folder: [IS477 raw data snapshot](https://uofi.box.com/s/alz9j0cq7p33m014fe2qy86cptyg7kau). They are not committed to this repository. The first step of the workflow is:

```
python scripts/download_data.py
```

This script downloads the files from Box into `data/raw/` and verifies every SHA-256 checksum before any later step runs. If a checksum does not match, the workflow stops. To fetch the data by hand instead, download all files from the Box folder and place them in `data/raw/`.

## Key definition: wet and dry days

A day is **wet** (`wet_day` = 1) only when the measured precipitation at O'Hare, `prcp_mm`, is greater than 0 mm. NOAA records some days as a **trace** of precipitation (flag `T`, too little to measure, stored as 0 mm). In this snapshot 79 of the 731 days are trace days, and we count them as **dry** (`wet_day` = 0). This gives 260 wet days and 471 dry days (392 with no precipitation and 79 with a trace). The flag `prcp_trace` keeps trace days identifiable, and the Q1 analysis also reports them as their own group. See [`data_dictionary.md`](data_dictionary.md).


## Data quality (Yifei Zhang)

### Before integration (raw files)

I first assessed the three raw files with [`scripts/assess_raw_quality.py`](scripts/assess_raw_quality.py). It prints a report, which is saved as [`results/raw_quality_assessment.txt`](results/raw_quality_assessment.txt). The details and the decision for each issue are in [`WorkLog.md`](WorkLog.md) (Dataset Quality Assessment).

- **Accuracy.** One person has an age of -59, and 1,965 people who are not passengers have age 0 (1,896 drivers, 41 pedestrians, 25 cyclists, and 3 non-motor users). 17 crashes have coordinates of 0,0, which is not a place in Chicago. The NOAA values are in plausible ranges, but the file does not state units, so precipitation and temperature had to be converted from tenths of a unit.
- **Completeness.** Age is missing for 143,698 of 491,892 people (29.21%), and `injury_classification` is blank for 101 people. 509 crashes have no injury totals, and these are the same 509 crashes with no People rows. Latitude and longitude are missing for 2,222 crashes (1.00%). Several optional flags are mostly blank, for example `hit_and_run_i` (67.52%) and `lane_cnt` (99.99%). NOAA has no missing values for the study period.
- **Timeliness.** Every crash date is between 2023-01-01 and 2024-12-31, and NOAA has all 731 days. The NOAA file also holds 28,518 rows outside the study period, which we filter out. Police were notified more than one day after the crash in 21,493 crashes, more than 30 days after in 372, and in 2025 or later in 139. We use the crash date, not the notification date.
- **Consistency.** There are no duplicate IDs or duplicate rows. For 25 crashes, the People file gives a different timestamp than the Crashes file (29 people differ by calendar day). In 240 crashes, `injuries_total` does not match the number of injured people in the People file, and 3 crashes disagree on the most severe injury.

Integration is feasible. Every person matches a crash on `crash_record_id` (491,892 of 491,892), every crash date has an O'Hare weather row (222,810 of 222,810), and 222,301 of 222,810 crashes (99.77%) have at least one person. The keys are complete and unique where they must be, so Crashes to People is a one-to-many join and Crashes to Weather is a many-to-one join. The problems above are not removed, they are handled by cleaning and by flags during integration.

### After integration (integrated tables)

I checked the quality of the integrated tables (`person_level.csv`, `crash_level.csv`, and `daily.csv`) with the same four headings I used for the raw files: accuracy, completeness, timeliness, and consistency. The checks are in [`scripts/analyze_q0_quality.py`](scripts/analyze_q0_quality.py). Every check, with its count, denominator, result, and how the issue was handled, is in [`q0_quality_checks.csv`](results/q0_quality_checks.csv) (check IDs A1-A7, C1-C6, T1-T6, S1-S21), and the missing-value count for every column of the three tables is in [`q0_quality_completeness.csv`](results/q0_quality_completeness.csv).

- **Accuracy.** No cleaned age is outside 0-110, all non-blank `injury_classification` values are official categories, and `injuries_total` equals the sum of its four injury components in all 222,301 crashes that have it. A few small issues remain. 503 drivers (0.13% of drivers) are recorded as age 1-15, which is implausible; I kept them as recorded, and leaving them out changes the 0-17 injury proportion by less than 0.1 percentage point. 364 crashes (0.16%) have a posted speed limit of 0 mph; I kept them because no research question uses speed. 23 people have an age over 100 (maximum 110); they are kept and all fall in 65+.
- **Completeness.** The largest gap is age: 145,664 of 491,892 people (29.61%) have no usable age, 143,698 blank in the source plus 1,966 invalid ages set to missing in cleaning. These people are not imputed; Q3 reports them as an "Unknown" age group. `injury_classification` is blank for 101 people (0.02%), who are left out of injury proportions rather than counted as not injured. 509 crashes (0.23%) have no People rows, and their people counts stay blank, not 0. Coordinates are missing for 2,239 crashes (1.00%). Weather and all join keys are complete.
- **Timeliness.** All crash times fall between 2023-01-01 00:00 and 2024-12-31 23:47, and the daily table has all 731 days of 2023-2024, each with at least one crash. The snapshot was downloaded on 2026-11-16 (UTC), 685 days after the study period ended, and no record was reported to the police after the download, so late reports are included. The police were notified more than 24 hours after the crash in 21,493 crashes (9.65%), more than 30 days later in 372, and in 2025 in 139. We use the crash date, not the notification date.
- **Consistency.** There are no duplicate keys. Every person matches a crash (491,892 / 491,892), every crash and person has an O'Hare weather row, and 222,301 of 222,810 crashes (99.77%) have people. The weather values for the same day agree across the three tables, daily and crash-level counts add up to the person table, `age_group` matches `age`, and `wet_day` equals `prcp_mm` > 0 in every row of every table (260 wet and 471 dry days, with the 79 trace days counted as dry). The cross-table disagreements flagged by integration are unchanged: 25 crashes with different timestamps, 240 where `injuries_total` differs from the injured people, 3 severity disagreements, 3 with blank severity but people listed, and 76 with unknown-injury people (340 crashes in `cross_table_review.csv`). The officer's weather and the O'Hare daily value often differ, which is expected because one is recorded at the crash time and place and the other is a daily total from one station: 2,232 of 25,149 crashes (8.88%) with precipitation-type weather recorded by the officer fall on dry O'Hare days, and 46,816 of 171,690 crashes (27.27%) recorded as CLEAR fall on wet O'Hare days.

Overall, the integrated tables are suitable for the four research questions if age missingness and unknown injuries are handled explicitly, as in Q3.

## Data cleaning

We cleaned the data with [`scripts/clean_data.py`](scripts/clean_data.py), written by Jacob Lee and extended by Eric Xu, and we followed the issues found in the raw quality assessment above. The rule was to fix clear errors, keep every record, and never fill in missing values with a guess. The script writes `data/clean/crashes_clean.csv`, `people_clean.csv`, and `weather_clean.csv`, and a [`cleaning_summary.json`](data/clean/cleaning_summary.json) with every count and the SHA-256 of each file. Each cleaning step below addresses one issue from the assessment.

| Issue found in the quality assessment | Cleaning operation | Result |
| --- | --- | --- |
| 17 crashes have coordinates of 0,0 (not a place in Chicago) | Set `latitude`, `longitude`, and `location` to missing and add the flag `invalid_coordinates`. The crash is kept | 2,239 crashes without coordinates, flagged with `missing_coordinates` |
| 509 crashes have a blank `injuries_total` and 512 a blank `most_severe_injury` | Keep them blank and add the flags `injury_total_missing` and `severity_missing`. Nothing is replaced with 0 | Missing injury information is never counted as "no injury" |
| One age of -59 and 1,965 non-passengers with age 0 | Set `age` to missing, keep the original in `age_original`, and add the flag `invalid_age` | 1,966 ages corrected. The 1,109 passengers aged 0 are kept because they can be infants |
| 29% of ages are missing | No imputation. Add `age_group` (0-17, 18-24, 25-34, 35-44, 45-54, 55-64, 65+, and Unknown) | 145,664 people are in the Unknown group |
| `injury_classification` is text and 101 values are blank | Strip spaces, use upper case, and add `injured` (1 for any injury, 0 for no indication of injury, blank for unknown) | 101 people have an unknown injury and are left out of injury proportions |
| Crash dates are timestamps | Add `crash_day` and `person_crash_day` as YYYY-MM-DD | `crash_day` is the key that joins weather |
| NOAA has 29,249 rows from 1946 to 2026 | Keep only station USW00094846 and the dates 2023-01-01 to 2024-12-31 | 731 weather days |
| NOAA values have no units in the header | Divide precipitation and temperatures by 10 to get mm and degrees Celsius | `prcp_mm`, `tmax_c`, `tmin_c` |
| 79 days have a trace of precipitation recorded as 0 | Add `prcp_trace` and define `wet_day` as `prcp_mm` > 0 | 260 wet days and 471 dry days, with the trace days counted as dry |
| Text such as "NA" was read as missing, and IDs and ages were saved as decimals (found when we compared the cleaned file with the assessment) | Read only empty cells as missing, read IDs as text, and store ages as whole numbers | Missing counts match the assessment, and `age` shows 54, not 54.0 |

Row counts did not change for crashes (222,810) or people (491,892). We did not remove outliers. For example, 503 drivers recorded as age 1-15 and 23 people over age 100 are kept as recorded because we cannot tell the correct value, and the post-integration checks A2 and A3 report them. Problems that only show up when the files are compared (crashes with no people, different timestamps, and injury totals that disagree) are handled during integration with flags. The step-by-step reasoning for each fix is in [`WorkLog.md`](WorkLog.md) (Data Cleaning and Data Cleaning (continued)), and every new column is described in [`data_dictionary.md`](data_dictionary.md).

## Data integration

[`scripts/integrate_data.py`](scripts/integrate_data.py) joins the three cleaned tables with pandas. It keeps every crash and every person, and it stops with an error if a join or a count is not what we expect. Each join is checked with `validate=` so that no join can repeat rows by mistake.

```mermaid
erDiagram
    CRASHES ||--o{ PEOPLE : "crash_record_id"
    WEATHER ||--o{ CRASHES : "date = crash_day"
    CRASHES {
        string crash_record_id PK
        datetime crash_date
        date crash_day
    }
    PEOPLE {
        string person_id PK
        string crash_record_id FK
    }
    WEATHER {
        date date PK
        float prcp_mm
        int wet_day
    }
```

1. **People to Crashes** on `crash_record_id`. Several people can be in one crash, so this is a many-to-one join.
2. **Crashes to Weather** on `crash_day` = `date`. There is one O'Hare row per day, so this is also many-to-one. People get their weather through the official crash date in the Crashes file, not through their own timestamp.
3. **Daily table.** Crashes are counted per day and joined onto the 731-day weather calendar, so every day appears.

| Output in `data/integrated/` | Rows | Unit and use |
| --- | ---: | --- |
| `person_level.csv` | 491,892 | One row per person, with weather. Used for Q2, Q3, and Q4 |
| `crash_level.csv` | 222,810 | One row per crash, with a people summary, flags, and weather |
| `daily.csv` | 731 | One row per day, with crash counts and weather. Used for Q1 |
| [`cross_table_review.csv`](data/integrated/cross_table_review.csv) | 340 | Crashes where the files disagree, with both values side by side |

The match rates are in [`integration_summary.json`](data/integrated/integration_summary.json): 491,892 of 491,892 people match a crash, 222,810 of 222,810 crashes match a weather day, and 222,301 crashes (99.77%) have at least one person. The 509 crashes without people stay in the crash and daily counts, and their injury counts stay blank, not 0. Where the files disagree, both values are kept and flagged: 25 crashes with different timestamps, 240 where `injuries_total` differs from the injured people, 3 where the most severe injury differs, and 76 with people whose injury is unknown. The details are in [`WorkLog.md`](WorkLog.md) (Data Integration). We used pandas, not OpenRefine, because the integration is one scripted step with no manual import or export.

## Workflow

The workflow is a chain of separate, single-purpose scripts, run in this order by [`scripts/run_all.py`](scripts/run_all.py):

| Step | Script | Input | Output |
| --- | --- | --- | --- |
| 1. Acquire and verify | [`scripts/download_data.py`](scripts/download_data.py) | Box snapshot | `data/raw/*.csv` (SHA-256 checked) |
| 2. Assess quality | [`scripts/assess_raw_quality.py`](scripts/assess_raw_quality.py) | `data/raw/` | Quality report, printed and saved as [`results/raw_quality_assessment.txt`](results/raw_quality_assessment.txt) (read-only for the data) |
| 3. Clean | [`scripts/clean_data.py`](scripts/clean_data.py) | `data/raw/` | `data/clean/` + `cleaning_summary.json` |
| 4. Integrate | [`scripts/integrate_data.py`](scripts/integrate_data.py) | `data/clean/` | `data/integrated/` + `integration_summary.json` |
| 5. Analyze | every `scripts/analyze_q*.py`, in name order (now [`analyze_q0_quality.py`](scripts/analyze_q0_quality.py), [`analyze_q1.py`](scripts/analyze_q1.py), [`analyze_q2.py`](scripts/analyze_q2.py), [`analyze_q3.py`](scripts/analyze_q3.py), and [`analyze_q4.py`](scripts/analyze_q4.py)) | `data/integrated/` | `results/q*_*.csv`, `results/q*_*.png`, `results/results_sha256.txt` |

Steps 3 and 4 check their own results (row counts, join match rates, and the cross-table counts from the quality assessment) and stop with an error if anything is different. The technical details are in [`WorkLog.md`](WorkLog.md) (Data Quality Assessment, Data Cleaning, Data Cleaning (continued), and Data Integration); [`StatusReport.md`](StatusReport.md) holds the concise Milestone 3 status report.

### Data lifecycle

We relate the project to the USGS Science Data Lifecycle (Plan, Acquire, Process, Analyze, Preserve, Publish/Share, with Describe, Manage Quality, and Backup and Secure as cross-cutting activities):

| USGS stage | What we did |
| --- | --- |
| Plan | [`ProjectPlan.md`](ProjectPlan.md): questions, roles, datasets, timeline, and constraints |
| Acquire | [`scripts/download_data.py`](scripts/download_data.py) downloads the frozen snapshot and checks SHA-256. The download queries are in [`acquisition_log.json`](data/raw/acquisition_log.json) |
| Process | [`scripts/clean_data.py`](scripts/clean_data.py) and [`scripts/integrate_data.py`](scripts/integrate_data.py) |
| Analyze | [`scripts/analyze_q1.py`](scripts/analyze_q1.py) to [`scripts/analyze_q4.py`](scripts/analyze_q4.py), with tables and figures in [`results/`](results/) |
| Preserve | The raw snapshot and the cleaned tables are kept in Box, with SHA-256 checksums and pinned package versions |
| Publish/Share | Public GitHub repository, the `final-project` release, the MIT License, and [`DATA_LICENSE.md`](DATA_LICENSE.md) |
| Describe (cross-cutting) | [`metadata.json`](metadata.json), [`data_dictionary.md`](data_dictionary.md), and [`REFERENCES.md`](REFERENCES.md) |
| Manage Quality (cross-cutting) | Quality assessments before and after integration, and the checks inside the cleaning and integration scripts |
| Backup and Secure (cross-cutting) | Git history on GitHub and the Box copies. The data are public, so no access control is needed |

## How to reproduce

The workflow needs **Python 3.12 or newer** (tested with Python 3.13 on Linux, Windows, and macOS; `numpy==2.5.5` does not install on Python 3.11). Package versions are pinned in [`requirements.txt`](requirements.txt). No accounts, API keys, or manual downloads are needed.

**Linux / macOS (bash or zsh):**

```
git clone https://github.com/ShroudXK/IS477_A_plus.git
cd IS477_A_plus
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_all.py
```

**Windows (PowerShell):**

```
git clone https://github.com/ShroudXK/IS477_A_plus.git
cd IS477_A_plus
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/run_all.py
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first, or use Command Prompt (cmd) and activate with `.venv\Scripts\activate.bat` instead.

No other steps or edits are needed. All paths are relative to the project folder. The full run takes a few minutes, most of it downloading about 274 MB of raw CSVs from Box. Each step can also be run on its own in the order above, for example `python scripts/integrate_data.py`. All CSV and JSON outputs are written with LF line endings, so the files are byte-identical on every operating system.

**Checking that your results match ours.** The SHA-256 of every cleaned and integrated table is recorded in [`data/clean/cleaning_summary.json`](data/clean/cleaning_summary.json) and [`data/integrated/integration_summary.json`](data/integrated/integration_summary.json), and the analysis outputs are listed in [`results/results_sha256.txt`](results/results_sha256.txt). After a run, `git status` should show no changes: the committed summary files and results are regenerated byte for byte. The GitHub Actions workflow [`.github/workflows/reproduce.yml`](.github/workflows/reproduce.yml) runs the full workflow from a fresh clone on Linux, Windows, and macOS and compares these hashes.

**Cleaned data on Box (optional).** For convenience, a copy of the cleaned tables is in the Box folder [IS477_clean_data](https://uofi.box.com/s/fkrjtcdoowhcme7po5cvf3kdi145cld0). You do not need it to reproduce our results, because `scripts/clean_data.py` regenerates the same files. Compare them with the SHA-256 values in [`data/clean/cleaning_summary.json`](data/clean/cleaning_summary.json).

## Repository structure

```
README.md              Project introduction
LICENSE                MIT License for the project software
DATA_LICENSE.md        Terms that apply to the source data and our derived tables
REFERENCES.md          Dataset and software citations
data_dictionary.md     Column-by-column documentation of cleaned and integrated tables
metadata.json          Schema.org Dataset metadata (JSON-LD)
ProjectPlan.md         Project plan
StatusReport.md        Milestone 3 status report (progress, timeline, changes, challenges, contributions)
WorkLog.md             Full technical work log (quality assessment, cleaning, integration, final report notes)
requirements.txt       Pinned Python packages
scripts/
  run_all.py                    Runs the whole workflow in order
  download_data.py              Step 1: download raw data from Box and check SHA-256
  assess_raw_quality.py         Step 2: quality assessment of the raw data
  clean_data.py                 Step 3: cleaning
  integrate_data.py             Step 4: integration and cross-table checks
  analyze_q0_quality.py         Step 5: post-integration quality assessment
  analyze_q1.py                 Step 5: Q1 analysis (daily crashes, wet vs dry days)
  analyze_q2.py                 Step 5: Q2 analysis (injured people by road user type)
  analyze_q3.py                 Step 5: Q3 analysis (injured people by age group)
  analyze_q4.py                 Step 5: Q4 analysis (road user injuries, wet vs dry days)
results/               Analysis tables (CSV), figures (PNG), and results_sha256.txt
.github/workflows/     reproduce.yml: full rerun on Linux, Windows, and macOS
data/raw/              Checksums and download log; raw CSVs are downloaded here (not committed)
data/clean/            Cleaned tables (CSVs not committed) and cleaning_summary.json
data/integrated/       person_level, crash_level, and daily tables (CSVs not committed),
                       cross_table_review.csv, and integration_summary.json
```

## Findings



### Q1: Daily crashes on days with and without precipitation (Eric Xu)

Using `data/integrated/daily.csv` (731 days, 2023-01-01 to 2024-12-31), Chicago averaged **314.3 reported crashes per day on wet days** (n = 260) and **299.5 on dry days** (n = 471). Wet days had **14.8 more crashes per day, about 4.9% more** (medians 310 vs 302). The difference is statistically significant with a Welch t-test (t = 3.97, p = 8.2e-05) and a Mann-Whitney U test (p = 0.00074). It is not explained by weekday or season: in a linear regression with weekday dummies the wet-day effect is 13.1 crashes/day (SE 3.3, p = 9.4e-05), and with weekday, month, and year dummies it is 15.4 crashes/day (SE 3.0, p = 2.7e-07). Crashes rise with the amount of precipitation: 307.9 per day for 0.1-2.5 mm, 313.1 for 2.6-10 mm, and 329.1 for more than 10 mm. Wet days had more crashes than dry days on every weekday except Sunday, where the two were about equal (275.1 vs 275.0). Trace-only days, which we count as dry, averaged 281.3 crashes, lower than days with no precipitation (303.2); 53 of the 79 trace days fall in November-March, the months with the fewest crashes, so this group mixes weather and season.

These are associations in observational data, not causal effects. Crash counts include only crashes reported to the Chicago Police Department, and precipitation is measured at one station (O'Hare), which may not match conditions across the whole city.

Tables: [`q1_summary.csv`](results/q1_summary.csv), [`q1_tests.csv`](results/q1_tests.csv), [`q1_by_precipitation.csv`](results/q1_by_precipitation.csv), [`q1_by_weekday.csv`](results/q1_by_weekday.csv). Figures:

![Daily crashes on wet vs dry days](results/q1_daily_crashes_wet_vs_dry.png)
![Mean daily crashes by precipitation amount](results/q1_mean_crashes_by_precipitation.png)
![Mean daily crashes by weekday, wet vs dry](results/q1_mean_crashes_by_weekday.png)

### Q2: Injured people by road user type (Jacob Lee)

I used `data/integrated/person_level.csv` (491,892 people) to examine the proportion of people injured among drivers, passengers, pedestrians, and cyclists. I used the `injured` column. I excluded 438 non-motor vehicle users and 63 non-contact vehicle users because they were not in one of the four road user groups. I also excluded 88 people with unknown injury status, leaving 491,303 people.

The injury proportion was highest for pedestrians (87.7%, 95% CI 86.9–88.5%), then for cyclists (72.1%, 95% CI 70.7–73.4%), then for passengers (13.9%, 95% CI 13.7–14.1%) and finally for drivers (7.0%, 95% CI 7.0–7.1%). The overall injury proportion across the four road user groups was 10.0%.

Pedestrians had an injury proportion approximately 12.5 times that of drivers, while cyclists had an injury proportion approximately 10.3 times that of drivers. Drivers had the lowest injury proportion but by far the highest number of injured (26,823). This again underlines the importance of looking at injury proportions rather than injury numbers when group sizes differ.

The differences between road user types were statistically significant (chi-square = 66,823.75, df = 3, p < 0.001) with a moderate association between road user type and injury status (Cramer’s V = 0.369). However, people involved in the same crash are not statistically independent, so the statistical test and confidence intervals have to be interpreted with caution.

These results describe injury proportions among people involved in reported crashes, not the overall risk of injury for each mode of transportation. Differences in travel exposure and unreported crashes are not accounted for. These are associations in observational data, not causal effects.

Tables: [`q2_by_road_user.csv`](results/q2_by_road_user.csv), [`q2_coverage.csv`](results/q2_coverage.csv), [`q2_tests.csv`](results/q2_tests.csv). Figure:

![Q2: Injury proportions by road user type](results/q2_injury_proportion_by_road_user.png)

### Q3: Injured people by age group (Yifei Zhang)

I used `data/integrated/person_level.csv` (491,892 people). A person is **injured** if `injury_classification` is REPORTED, NOT EVIDENT; NONINCAPACITATING INJURY; INCAPACITATING INJURY; or FATAL (`injured` = 1). The 101 people with a blank injury classification are left out of the proportions. I used the age groups already created in cleaning: 0-17, 18-24, 25-34, 35-44, 45-54, 55-64, and 65+. The 145,664 people with no usable age (29.61%) are reported as "Unknown" and left out of the age-group proportions, which leaves 346,226 people with both a known age and a known injury status.

The proportion of injured people is highest for ages 0-17 (**18.7%**, 95% CI 18.2-19.2%), then falls with age: 14.1% for 18-24, 13.2% for 25-34, 11.9% for 35-44, and **11.2%** for 45-54, the lowest. It rises slightly for older people, to 11.9% for 55-64 and 12.3% for 65+. Among people with a known age, 13.0% were injured. The differences between age groups are statistically significant (chi-square = 998.5, df = 6, p = 1.9e-212), but the association is weak (Cramer's V = 0.054).

Part of the high 0-17 proportion comes from who is in that group: 79.6% of people aged 0-17 are passengers, and 5.8% are pedestrians, cyclists, or other non-motor users, who are injured much more often. When each age group is reweighted to the overall mix of person types, the 0-17 proportion drops to 13.9%, close to 18-24 (13.6%) and 25-34 (13.7%). Among drivers only, the proportion falls steadily from 10.9% (0-17) to about 8.6% (45-54 and older).

The Unknown age group has a much lower injury proportion, **3.2%**. People with a missing age are also more often in crashes marked as hit-and-run (55.8% of all 145,664 people with no usable age; 56.3% of the 143,698 blank in the source and 14.7% of the 1,966 invalid ages set to missing, compared with 15.7% of people with a known age). Missing age is therefore not random, so the age-group proportions describe people whose age was recorded.

These are associations in reported crashes, not causal effects. People in crashes that were not reported to the police are not in the data.

Tables: [`q3_by_age_group.csv`](results/q3_by_age_group.csv), [`q3_age_coverage.csv`](results/q3_age_coverage.csv), [`q3_by_age_and_person_type.csv`](results/q3_by_age_and_person_type.csv), [`q3_tests.csv`](results/q3_tests.csv). Figure:

![Proportion of injured people by age group](results/q3_injury_proportion_by_age_group.png)

The SHA-256 of every results CSV is in [`results/results_sha256.txt`](results/results_sha256.txt). The CSV files are byte-identical on Linux, Windows, and macOS. The PNG figures are regenerated identically on the same system, but their bytes can differ slightly between operating systems because of font rendering, so compare the CSV files when checking our results.

### Q4: Do injury proportions by road user type differ between wet and dry days? (Jiacheng Lin)

We found no clear evidence that injury proportions differed between wet and dry days among drivers, passengers, pedestrians, or cyclists involved in reported Chicago crashes in 2023–2024. The estimated injury proportions were lower on wet days for drivers, passengers, and cyclists, and higher for pedestrians. All four 95% confidence intervals for the differences included zero.

| Road user type | Dry days: injured / known (%) | Wet days: injured / known (%) | Wet minus dry (percentage points; 95% CI) |
| --- | ---: | ---: | ---: |
| Drivers | 17,098 / 241,222 (7.09%) | 9,725 / 140,291 (6.93%) | −0.16 [−0.38, +0.07] |
| Passengers | 8,866 / 62,821 (14.11%) | 4,892 / 36,195 (13.52%) | −0.60 [−1.23, +0.03] |
| Pedestrians | 3,464 / 3,959 (87.50%) | 2,156 / 2,450 (88.00%) | +0.50 [−1.19, +2.19] |
| Cyclists | 2,199 / 3,024 (72.72%) | 948 / 1,341 (70.69%) | −2.02 [−4.75, +0.70] |

The left panel of the figure shows the injury proportion on dry and wet days for each road user type. The right panel shows the wet minus dry difference with its 95% confidence interval. Pedestrians had the highest injury proportion on both wet and dry days, followed by cyclists, passengers, and drivers.

![Q4: Injury proportions on wet and dry days](results/q4_injury_proportions_wet_dry.png)

We used the same four road user groups and injury definition as Q2. Of 491,892 people, 501 were outside those groups and 88 within those groups had unknown injury status, leaving 491,303 people. For each road user and weather group, we divided the number injured by the number with known injury status. Wet days had measurable precipitation at O'Hare. The 79 days with only trace precipitation counted as dry in the main analysis.

We grouped observations by crash date when estimating uncertainty because people involved in the same crash or crashes on the same day may share conditions. The joint test for a wet versus dry difference across the four groups gave p = 0.202. The test of whether the wet versus dry difference varied by road user type gave p = 0.231. Excluding trace days did not change the conclusion. Cyclists had the largest estimated gap, at 2.02 percentage points lower on wet days, but also the widest confidence interval.

Q1 found more reported crashes per day on wet days. Q4 asks a different question: among people already involved in reported crashes, what share were injured? The results do not tell us how precipitation affects injury risk per trip.

**Q4 files:** [Analysis script](scripts/analyze_q4.py) · [Results table](results/q4_by_road_user_and_weather.csv) · [Coverage](results/q4_coverage.csv) · [Tests](results/q4_tests.csv)

## Challenges

**Matching citywide crashes to one weather station.** NOAA provides one daily observation from O'Hare, while the police records describe crashes at different times and locations. A crash classified as occurring on a wet day might have happened before precipitation began or in a neighborhood that stayed dry. In the [post-integration checks](results/q0_quality_checks.csv), 27.27% of crashes coded CLEAR by the reporting officer occurred on days classified as wet at O'Hare. This does not necessarily mean that either source is wrong. The measurements describe different places and time windows. We kept both and used the station record consistently to classify days.

**Choosing the right denominator.** Q1 counts reported crashes per day. Q2 through Q4 examine injury proportions among people involved in those crashes. We do not know how many people traveled on wet and dry days, how far they went, or how many crashes were never reported. A higher count on wet days could reflect differences in traffic volume, travel behavior, or crash risk. Without exposure data, we cannot separate those explanations or estimate injury risk per trip. This is also why the Q1 and Q4 findings can differ without contradicting each other.

**Handling missing and conflicting records.** We retained 509 crashes without matching People records for the daily crash analysis, but those crashes could not contribute to the person-level injury proportions. We excluded unknown injury classifications rather than assuming no injury. Age posed a larger challenge because nearly 30% of people did not have a usable age. Missing age was also related to crash circumstances, so the people with known ages may not represent everyone involved in a reported crash. When crash and person records gave different timestamps or injury totals, we used a documented rule or flagged the discrepancy instead of guessing. The [cross-table review](data/integrated/cross_table_review.csv) preserves those cases for inspection.

**Interpreting the uncertainty.** People in the same crash, and people in different crashes on the same day, can share conditions. Q4 accounts for this when estimating uncertainty by crash date. It does not account for related conditions across several days, such as a storm that lasts through a weekend. The wet and dry comparisons also do not adjust for seasonal differences, traffic, or roadway conditions. The pedestrian and cyclist groups were smaller, which made their estimates less precise. Finally, the binary injury measure combines several severity categories, so it does not say whether serious injuries varied with weather.

**Keeping the results repeatable.** Because the public datasets change over time, rerunning the original downloads later could give different results. We documented a frozen snapshot in the [acquisition log](data/raw/acquisition_log.json) and recorded the [checksums](data/raw/checksums.sha256). Keeping the inputs fixed lets another reader distinguish a difference caused by updated source records from a difference caused by the cleaning or analysis.

## Future Work

**Measure weather closer to each crash.** A follow-up could link hourly station records or local radar estimates to the reported crash time and location. This would help distinguish precipitation near a crash from precipitation that fell elsewhere in Chicago or at another time of day. We could compare those estimates with the weather and road surface conditions recorded by officers and examine rain, snow, and ice separately. Some crashes do not have usable coordinates, so the follow-up should report how many can be linked and whether the linked crashes differ from the full set of reported crashes.

**Add a measure of travel exposure.** Vehicle counts, pedestrian and bicycle counters, and travel surveys could help estimate how much people travel under different weather conditions. Combining these measures with crash records by time and location could support estimates of crashes or injuries per trip or mile. This would help distinguish a reduction in how much people cycle on wet days from a change in how risky a cycling trip is. Exposure data may be less complete for some modes or neighborhoods, so a follow-up should document where the estimates are reliable and where comparisons are limited.

**Compare more similar conditions.** A follow-up could account for month, weekday, time of day, roadway characteristics, and traffic when comparing wet and dry conditions. Reporting those adjusted comparisons alongside the current estimates would show how much the results depend on differences between the two sets of days. Adding more years could improve precision for cyclists and pedestrians and show whether the patterns are consistent over time. With more observations, we could also examine serious and fatal injuries separately. Resampling weeks or storm periods would help test how sensitive the results are to related weather conditions across consecutive days.

**Investigate why some information is missing.** The [Q3 coverage results](results/q3_age_coverage.csv) show that people with missing ages differed from those with known ages. Future work could examine whether age recording varies by road user type, hit-and-run status, weather, or year. We could then test how the age findings change under different assumptions about people whose ages were not recorded. A separate review of the reporting process could clarify why some crashes have no matching People records and why some injury counts disagree. Understanding how these gaps arise would help determine whether they can be addressed in a future analysis.

**Carry forward the counting rules and data checks.** One lesson from this project is that the unit of analysis needs to be clear before a comparison is made. Keeping separate daily, crash, and person tables helped us avoid mixing denominators. Future versions should keep these tables separate and publish the inclusion rules and sample sizes with each result. They should also check that people are counted once, that weather is linked using the official crash date, and that missing outcomes are not automatically recorded as no injury. This would make later updates easier to review and help readers see whether a change reflects a new traffic pattern or a change in the data or methods.

## License

The project software is released under the [MIT License](LICENSE). The source datasets and our derived tables follow the terms in [DATA_LICENSE.md](DATA_LICENSE.md). A machine-readable description of the project dataset is in [metadata.json](metadata.json). Column meanings, units, and cleaning steps are in [data_dictionary.md](data_dictionary.md).

## Data terms

This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org, the official website of the City of Chicago. The City of Chicago makes no claims as to the content, accuracy, timeliness, or completeness of any of the data provided at this site. The data provided at this site is subject to change at any time. It is understood that the data provided at this site is being used at one's own risk.

The NOAA GHCN-Daily observations used here are a U.S. government work. Please cite the dataset and the Menne et al. (2012) article as listed in [REFERENCES.md](REFERENCES.md). Full source terms are in [DATA_LICENSE.md](DATA_LICENSE.md).

## References

City of Chicago. *Traffic Crashes - Crashes* (dataset id `85ca-t3if`) [dataset]. Chicago Data Portal. https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if. Accessed 16 November 2026. SODA API used: https://data.cityofchicago.org/resource/85ca-t3if.csv. Data owner: Chicago Police Department.

City of Chicago. *Traffic Crashes - People* (dataset id `u6pd-qa9d`) [dataset]. Chicago Data Portal. https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d. Accessed 16 November 2026. SODA API used: https://data.cityofchicago.org/resource/u6pd-qa9d.csv. Data owner: Chicago Police Department.

Menne, M. J., Durre, I., Korzeniewski, B., McNeill, S., Thomas, K., Yin, X., Anthony, S., Ray, R., Vose, R. S., Gleason, B. E., and Houston, T. G. (2012). *Global Historical Climatology Network - Daily (GHCN-Daily), Version 3* [dataset]. NOAA National Climatic Data Center. https://doi.org/10.7289/V5D21VHZ. Subset used: station USW00094846 (Chicago O'Hare International Airport), daily summaries file https://www.ncei.noaa.gov/data/daily-summaries/access/USW00094846.csv, accessed 16 November 2026.

Menne, M. J., Durre, I., Vose, R. S., Gleason, B. E., and Houston, T. G. (2012). An overview of the Global Historical Climatology Network-Daily database. *Journal of Atmospheric and Oceanic Technology, 29*, 897-910. https://doi.org/10.1175/JTECH-D-11-00103.1.

Python Software Foundation. *Python* (Version 3.13) [software]. https://www.python.org/.

The pandas development team. (2026). *pandas-dev/pandas: Pandas* (Version v3.1.1) [software]. Zenodo. https://doi.org/10.5281/zenodo.23955360.

McKinney, W. (2010). Data structures for statistical computing in Python. In S. van der Walt and J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56-61). https://doi.org/10.25080/Majora-92bf1922-00a.

Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*, 357-362. https://doi.org/10.1038/s41586-020-2649-2.

Reitz, K., and contributors. *Requests: HTTP for Humans* (Version 2.34.2) [software]. https://requests.readthedocs.io/en/stable/.

Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261-272. https://doi.org/10.1038/s41592-019-0686-2. Version used: SciPy 1.18.1.

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90-95. https://doi.org/10.1109/MCSE.2007.55. Version used: Matplotlib 3.11.2.

GitHub, Inc. *GitHub Actions* [software]. https://github.com/features/actions. Used to run the full workflow on Linux, Windows, and macOS.

The same reference list is also in [REFERENCES.md](REFERENCES.md).
