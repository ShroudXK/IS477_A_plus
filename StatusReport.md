# Status Report

This interim report for *Chicago Traffic Safety: Weather, Crash Frequency, and Injury Patterns* is current as of November 19, 2026. Acquisition, quality assessment, cleaning, and integration are complete; later quality assessment, analysis, documentation, and the final report remained at that time. **Update, December 9, 2026:** all tasks are now complete, so the task list and timeline below show their final status. The rest of this report is unchanged.

## Task Progress

1. **Confirm scope and responsibilities** (completed October 22). The team agreed on the four research questions, the 2023–2024 Chicago and NOAA scope, and the roles in [`ProjectPlan.md`](ProjectPlan.md) and [`README.md`](README.md).

2. **Verify dataset feasibility** (completed October 30 by Yifei Zhang and Eric Xu). The three sources share usable linkage fields (`crash_record_id` and calendar date) and cover the study period.

3. **Acquire and document data** (completed November 16–18, later than November 6). We froze a raw snapshot of 222,810 crashes, 491,892 people, and the full NOAA O'Hare file (29,249 rows) in the [IS477 raw data](https://uofi.box.com/s/alz9j0cq7p33m014fe2qy86cptyg7kau) Box folder. [`scripts/download_data.py`](scripts/download_data.py) writes the files to `data/raw/` and checks SHA-256 values in [`data/raw/checksums.sha256`](data/raw/checksums.sha256) and [`data/raw/acquisition_log.json`](data/raw/acquisition_log.json).

4. **Assess source data quality** (completed November 18 by Yifei Zhang). See [`WorkLog.md`](WorkLog.md) (Dataset Quality Assessment) and [`scripts/assess_raw_quality.py`](scripts/assess_raw_quality.py). The assessment confirmed unique IDs, complete 2023–2024 crash dates, 731 complete weather days, and issues later handled in cleaning and integration: invalid ages and coordinates, 509 crashes with no People rows, and cross-table disagreements.

5. **Clean datasets** (completed November 18–19). Jacob Lee wrote [`scripts/clean_data.py`](scripts/clean_data.py). Eric Xu checked it against the quality assessment, fixed pandas default-NA parsing and float-cast IDs and ages, and updated the documentation, `.gitignore`, and pinned dependencies. All crash and person rows were kept (222,810 and 491,892); weather was filtered to 731 study-period days. See [`WorkLog.md`](WorkLog.md) (Data Cleaning), [`data/clean/cleaning_summary.json`](data/clean/cleaning_summary.json), and the [IS477_clean_data](https://uofi.box.com/s/fkrjtcdoowhcme7po5cvf3kdi145cld0) Box copy, which the workflow regenerates.

6. **Integrate datasets** (completed November 19 by Eric Xu). [`scripts/integrate_data.py`](scripts/integrate_data.py) joins people to crashes on `crash_record_id` and weather on the Crashes calendar date, writing `person_level.csv` (491,892 rows), `crash_level.csv` (222,810), `daily.csv` (731), and [`data/integrated/cross_table_review.csv`](data/integrated/cross_table_review.csv) (340 crashes). People-to-crash and crash-to-weather matches are 100%; 99.77% of crashes (222,301 / 222,810) have at least one person. [`scripts/run_all.py`](scripts/run_all.py) runs download, quality assessment, cleaning, and integration in order. A fresh clone finished in about 31 seconds with all 24 checks passing. See [`data/integrated/integration_summary.json`](data/integrated/integration_summary.json) and [`WorkLog.md`](WorkLog.md) (Data Integration).

7. **Assess integrated data quality** (completed December 7; due November 21). Yifei Zhang assessed the four quality dimensions on the integrated tables, including match rates and the 340 flagged records, with [`scripts/analyze_q0_quality.py`](scripts/analyze_q0_quality.py). The results are in [`results/q0_quality_checks.csv`](results/q0_quality_checks.csv).

8. **Analyze and visualize** (completed December 7–8; due November 25). The leads were: Q1, Eric Xu, daily crashes vs. precipitation (`daily.csv`); Q2, Jacob Lee, injuries by roadway user type, using cleaned person categories; Q3, Yifei Zhang, injuries by age group, tied to the age quality checks; Q4, Jiacheng Lin, user-type injuries by precipitation. Q2–Q4 use `person_level.csv`. The scripts are `scripts/analyze_q1.py` to `scripts/analyze_q4.py`, and the tables and figures are in [`results/`](results/).

9. **Document and reproduce the workflow** (completed December 7–8; due November 26). The automated workflow, pinned [`requirements.txt`](requirements.txt), README reproduction steps, [`data_dictionary.md`](data_dictionary.md), and [`metadata.json`](metadata.json) are done. A GitHub Actions workflow reruns everything on Linux, Windows, and macOS.

10. **Review ethics and limitations** (completed December 7–9; due November 27). The team reviewed privacy, bias, coverage gaps, and interpretation limits, including single-station weather and the 509 crashes with no People records. The results are in the README and in [`DATA_LICENSE.md`](DATA_LICENSE.md).

11. **Complete the final report and submission** (completed December 8–9; due November 27). Jiacheng Lin compiled the final report in [`README.md`](README.md). It explains why crashes without People records still count in daily totals and why missing injury values are not treated as “no injury,” and it includes findings for all four questions.

## Updated Timeline

| Original Target | Updated / Actual | Task | Owner(s) | Status |
| --- | --- | --- | --- | --- |
| Oct. 30 | Oct. 22 | Confirm scope and responsibilities | All members | Completed |
| Oct. 30 | Oct. 30 | Verify dataset feasibility | Yifei Zhang; Eric Xu | Completed |
| Nov. 6 | Nov. 16–18 | Acquire and document data | All members | Completed |
| Nov. 13 | Nov. 18 | Assess source data quality | Yifei Zhang | Completed |
| Nov. 13 | Nov. 18–19 | Clean datasets | Jacob Lee; Eric Xu | Completed |
| Nov. 13 | Nov. 19 | Integrate datasets | Eric Xu | Completed |
| Nov. 13 | Dec. 7 | Assess integrated data quality | Yifei Zhang | Completed |
| Nov. 20 | Dec. 7–8 | Analyze and visualize | All members | Completed |
| Nov. 20 | Dec. 7–8 | Document and reproduce workflow | Jiacheng Lin; Eric Xu | Completed |
| Nov. 27 | Dec. 7–9 | Review ethics and limitations | All members | Completed |
| Nov. 27 | Dec. 8–9 | Complete the final report and submission | Jiacheng Lin; all members | Completed |

Completed dates are actual. The first column keeps the original targets.

## Changes to the Project Plan

Instructor feedback on Milestone 2 was: "Congrats. That is a great plan. Good research questions and well-described datasets." No revisions were requested, so the research questions and datasets are unchanged.

Four updates during execution:

(a) **Cleaning roles.** Data Cleaning is now shared by Jacob Lee and Eric Xu. Integration checks found that pandas' default NA rules and float-casting of IDs and ages would have distorted the cleaned People file. Eric fixed those issues on top of Jacob's script; see [`WorkLog.md`](WorkLog.md) (Data Cleaning).

(b) **Integration outputs.** The plan called for two analysis tables. The workflow now produces three (`crash_level.csv`, `person_level.csv`, and `daily.csv`) plus [`cross_table_review.csv`](data/integrated/cross_table_review.csv), so each question has the right unit of analysis.

(c) **Automation.** Instead of OpenRefine, [`scripts/run_all.py`](scripts/run_all.py) calls the single-purpose stage scripts in order. Reproduction requires no manual steps.

(d) **Data storage.** Raw and cleaned CSVs exceed GitHub's 100 MB limit, so they are hosted on UIUC Box and retrieved with SHA-256 verification.

## Challenges and Resolutions

1. **Pandas default NA parsing and float-cast IDs and ages.** Literal `"NA"` was read as missing, and IDs and ages were written as decimals, so a text join on `vehicle_id` would have failed. [`scripts/clean_data.py`](scripts/clean_data.py) now treats only blank cells as missing and stores IDs as text and ages as nullable whole numbers.

2. **Cross-table inconsistencies (X2–X5).** Timestamps, injury totals, and severity disagree for some crashes. Deleting or “correcting” these rows would hide the conflict and could bias results. The 340 affected crashes are flagged in [`cross_table_review.csv`](data/integrated/cross_table_review.csv) and kept as recorded.

3. **Large CSVs over GitHub's 100 MB limit.** Raw and cleaned crash and people files are hosted on Box, downloaded by [`scripts/download_data.py`](scripts/download_data.py), and checked with SHA-256 hashes before later steps run.

4. **Single-station weather and unmatched crashes.** All weather comes from one O'Hare station, and 509 crashes (0.23%) have no People records. Analysis will treat the weather as a city-wide daily summary, keep the 509 crashes in daily counts but not in injury proportions, and, when needed, report results with and without the 340 flagged records.

5. **Tight schedule after integration.** Quality assessment, cleaning, and integration finished on November 18–19, later than the November 13 target, leaving less time for the remaining quality check, analysis, and data dictionary. We shifted those targets and proposed role-aligned question leads so work can proceed in parallel.

## Team Contributions

**Eric Xu:** I lead data integration and contributed follow-up cleaning. I added the Box download script and SHA-256 checks, reviewed Jacob's cleaning against Yifei's assessment, and fixed pandas default-NA parsing and float-cast IDs and ages in `scripts/clean_data.py`. I pinned package versions, updated `.gitignore`, wrote `scripts/integrate_data.py` and `scripts/run_all.py`, verified a fresh-clone rerun, and wrote the Data Cleaning (continued) and Data Integration sections now archived in [`WorkLog.md`](WorkLog.md).

**Jacob Lee.** I cleaned the three datasets by fixing invalid ages and coordinates while keeping the original records. I also handled missing values without replacing them with incorrect information and converted NOAA weather measurements into standard units. After checking the results, I uploaded the cleaned datasets to Box and shared them with team for data integration and further data cleaning process. 

**Yifei Zhang.** I led data quality assessment. I assessed accuracy, completeness, timeliness, and consistency on the raw files, wrote [`scripts/assess_raw_quality.py`](scripts/assess_raw_quality.py), and recorded the findings in [`WorkLog.md`](WorkLog.md) (Dataset Quality Assessment) to guide cleaning and integration. I then assessed the integrated tables with [`scripts/analyze_q0_quality.py`](scripts/analyze_q0_quality.py).

**Jiacheng Lin.** I was responsible for writing the final data report for our study of Chicago traffic crashes and daily weather in 2023–2024. I reviewed the team's data quality and cleaning sections and identified two decisions the report needed to explain: why crashes without matching person records still count toward daily crash totals, and why missing injury information should not be treated as “no injury.” After the team verified the joins and finalized the tables and figures, I incorporated the findings for all four research questions into the final report in [`README.md`](README.md).
