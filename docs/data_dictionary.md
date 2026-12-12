# Data dictionary

## `data/raw/surgeries.csv` / table `surgeries` in `hospital.db` — one row per scheduled surgery (18,280 rows)

| Column | Type | Description |
|---|---|---|
| `case_id` | string | Synthetic case ID, e.g. `CASE-00001` |
| `scheduled_datetime`, `date` | datetime/date | Scheduled start |
| `year`, `month`, `year_month`, `weekday` | int/string | Calendar fields |
| `department` | string | 8 surgical departments |
| `procedure` | string | Named procedure within the department |
| `urgency` | string | Elective / Urgent / Emergency |
| `operating_room` | string | OR-01 … OR-10 |
| `surgeon_id`, `surgeon` | string | Fictional surgeon (32) |
| `anesthesiologist_id`, `anesthesiologist` | string | Fictional anesthesiologist (14) |
| `nursing_team_id`, `nursing_team` | string | Nursing Team A–J |
| `patient_age_band` | string | 0-17, 18-39, 40-59, 60-74, 75+ |
| `patient_gender` | string | Female / Male |
| `asa_score` | int | ASA physical status 1–4 |
| `complexity` | string | Low / Medium / High |
| `planned_duration_min` | int | Planned theatre time |
| `status` | string | Completed / Cancelled |
| `cancellation_reason` | string | Reason (cancelled cases only) |
| `cancellation_timing` | string | When cancelled, from ">7 days before" to "In operating room" |
| `actual_duration_min` | float | Actual duration (completed only) |
| `start_delay_min` | float | Minutes late vs scheduled start (completed only) |
| `complication` | bool | Any recorded complication (completed only) |
| `length_of_stay_days` | float | Hospital length of stay (completed only) |
| `readmission_30d` | bool | Readmitted within 30 days (completed only) |
| `revenue_usd`, `cost_usd`, `profit_usd` | float | Case finances; cancelled cases have zero revenue and sunk preparation cost |

## `data/processed/*.csv`

| File | Grain | Contents |
|---|---|---|
| `monthly_summary.csv` | month | Scheduled/completed/cancelled, rates, delay, quality, finances |
| `department_summary.csv` | department | Same KPIs per department |
| `cancellation_reasons.csv` | reason | Cases, share of cancellations, sunk cost |
| `cancellation_timing.csv` | timing | Cases and share by cancellation timing |
| `staff_surgeons.csv` | surgeon | Full-year surgeon performance |
| `staff_anesthesiologists.csv` | anesthesiologist | Full-year performance |
| `staff_nursing_teams.csv` | nursing team | Full-year performance |
| `urgency_summary.csv` | urgency | Elective/urgent/emergency comparison |
| `weekday_summary.csv` | weekday | Weekday effect |
| `or_utilization.csv` | OR × month | Occupied vs available minutes, utilization rate |
