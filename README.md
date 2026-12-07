# Chicago Traffic Safety: Weather, Crash Frequency, and Injury Patterns

This is the public repository for our IS 477 group project.

## Overview

This project looks at how daily weather and driving conditions are related to traffic crashes and injuries in Chicago. We combine two Chicago Data Portal datasets on reported crashes and the people involved in them, covering 2023–2024, with daily weather observations from the NOAA GHCN-Daily station at O'Hare International Airport. Our aim is to see whether crashes happen more often, or lead to more injuries, on days with certain weather conditions, and whether injury patterns differ by roadway user type and age group.

## Research questions

1. **Primary question:** How does the average daily number of reported traffic crashes in Chicago differ between days with and without precipitation?

2. **Supporting question:** Among people involved in reported crashes, how does the proportion sustaining injuries differ among drivers, passengers, pedestrians, and cyclists?

3. **Supporting question:** How does the proportion of injured people vary across age groups among those involved in reported crashes?

4. **Supporting question:** Do injury proportions for different roadway user types vary between days with and without precipitation?

## Datasets

We use three complementary datasets. The Chicago crash and people records are joined by crash ID. Daily weather is then joined by date.

| Dataset | Source | Link |
| --- | --- | --- |
| Chicago Traffic Crashes — Crashes (`85ca-t3if`) | Chicago Data Portal; City of Chicago / Chicago Police Department | [Crashes dataset](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data) |
| Chicago Traffic Crashes — People (`u6pd-qa9d`) | Chicago Data Portal; City of Chicago / Chicago Police Department | [People dataset](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d) |
| NOAA GHCN-Daily, Chicago O'Hare (`USW00094846`) | NOAA National Centers for Environmental Information | [DOI 10.7289/V5D21VHZ](https://doi.org/10.7289/V5D21VHZ); [station page](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00094846/detail); [daily summaries CSV](https://www.ncei.noaa.gov/data/daily-summaries/access/USW00094846.csv) |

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

## Team

| Team member | Role |
| --- | --- |
| Eric Xu | Data Cleaning (continued); Data Integration |
| Jacob Lee | Data Cleaning |
| Yifei Zhang | Data Quality Assessment |
| Jiacheng Lin | Final data report |

All members will also review the integrated data, analysis, and final deliverables. Each member will lead the analysis for one of the four research questions.

## Workflow

The workflow is a chain of separate, single-purpose scripts, run in this order by [`scripts/run_all.py`](scripts/run_all.py):

| Step | Script | Input | Output |
| --- | --- | --- | --- |
| 1. Acquire and verify | [`scripts/download_data.py`](scripts/download_data.py) | Box snapshot | `data/raw/*.csv` (SHA-256 checked) |
| 2. Assess quality | [`scripts/Data quality Assessment.py`](scripts/Data%20quality%20Assessment.py) | `data/raw/` | Printed quality report (read-only) |
| 3. Clean | [`scripts/clean_data.py`](scripts/clean_data.py) | `data/raw/` | `data/clean/` + `cleaning_summary.json` |
| 4. Integrate | [`scripts/integrate_data.py`](scripts/integrate_data.py) | `data/clean/` | `data/integrated/` + `integration_summary.json` |
| 5. Analyze | every `scripts/analyze_q*.py`, in name order (now [`analyze_q1.py`](scripts/analyze_q1.py)) | `data/integrated/` | `results/q*_*.csv`, `results/q*_*.png`, `results/results_sha256.txt` |

Steps 3 and 4 check their own results (row counts, join match rates, and the cross-table counts from the quality assessment) and stop with an error if anything is different. The technical details are in [`WorkLog.md`](WorkLog.md) (Data Quality Assessment, Data Cleaning, Data Cleaning (continued), and Data Integration); [`StatusReport.md`](StatusReport.md) holds the concise Milestone 3 interim status report.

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
README.md              Project introduction (the final report will later be written here)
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
  Data quality Assessment.py    Step 2: quality assessment of the raw data
  clean_data.py                 Step 3: cleaning
  integrate_data.py             Step 4: integration and cross-table checks
  analyze_q1.py                 Step 5: Q1 analysis (daily crashes, wet vs dry days)
results/               Analysis tables (CSV), figures (PNG), and results_sha256.txt
.github/workflows/     reproduce.yml: full rerun on Linux, Windows, and macOS
data/raw/              Checksums and download log; raw CSVs are downloaded here (not committed)
data/clean/            Cleaned tables (CSVs not committed) and cleaning_summary.json
data/integrated/       person_level, crash_level, and daily tables (CSVs not committed),
                       cross_table_review.csv, and integration_summary.json
```

## Results

### Q1: Daily crashes on days with and without precipitation (Eric Xu)

Using `data/integrated/daily.csv` (731 days, 2023-01-01 to 2024-12-31), Chicago averaged **314.3 reported crashes per day on wet days** (n = 260) and **299.5 on dry days** (n = 471). Wet days had **14.8 more crashes per day, about 4.9% more** (medians 310 vs 302). The difference is statistically significant with a Welch t-test (t = 3.97, p = 8.2e-05) and a Mann-Whitney U test (p = 0.00074). It is not explained by weekday or season: in a linear regression with weekday dummies the wet-day effect is 13.1 crashes/day (SE 3.3, p = 9.4e-05), and with weekday, month, and year dummies it is 15.4 crashes/day (SE 3.0, p = 2.7e-07). Crashes rise with the amount of precipitation: 307.9 per day for 0.1-2.5 mm, 313.1 for 2.6-10 mm, and 329.1 for more than 10 mm. Wet days had more crashes than dry days on every weekday except Sunday, where the two were about equal (275.1 vs 275.0). Trace-only days, which we count as dry, averaged 281.3 crashes, lower than days with no precipitation (303.2); 53 of the 79 trace days fall in November-March, the months with the fewest crashes, so this group mixes weather and season.

These are associations in observational data, not causal effects. Crash counts include only crashes reported to the Chicago Police Department, and precipitation is measured at one station (O'Hare), which may not match conditions across the whole city.

Tables: [`q1_summary.csv`](results/q1_summary.csv), [`q1_tests.csv`](results/q1_tests.csv), [`q1_by_precipitation.csv`](results/q1_by_precipitation.csv), [`q1_by_weekday.csv`](results/q1_by_weekday.csv). Figures:

![Daily crashes on wet vs dry days](results/q1_daily_crashes_wet_vs_dry.png)
![Mean daily crashes by precipitation amount](results/q1_mean_crashes_by_precipitation.png)
![Mean daily crashes by weekday, wet vs dry](results/q1_mean_crashes_by_weekday.png)

The SHA-256 of every results CSV is in [`results/results_sha256.txt`](results/results_sha256.txt). The CSV files are byte-identical on Linux, Windows, and macOS. The PNG figures are regenerated identically on the same system, but their bytes can differ slightly between operating systems because of font rendering, so compare the CSV files when checking our results.

## Current status

Data acquisition, quality assessment, cleaning, integration, and the Q1 analysis are finished and run end to end with `scripts/run_all.py`. The post-integration quality assessment, the Q2-Q4 analyses (`scripts/analyze_q2.py` to `analyze_q4.py`, which `run_all.py` will pick up automatically), and the final report are in progress. The project plan is in [`ProjectPlan.md`](ProjectPlan.md), and the Milestone 3 status report is in [`StatusReport.md`](StatusReport.md).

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

The same reference list is also in [REFERENCES.md](REFERENCES.md).
