# Power BI package — Hospital Operations Analytics

This folder is a **Power BI-ready model package**, not a binary `.pbix` file.
Follow these steps in Power BI Desktop and the report is built in about
10 minutes, with the same numbers as the dashboard, Excel workbook and report.

## 1. Import the tables

Home → Get data → Text/CSV, and import every CSV in this folder:

- `fact_surgeries.csv` (18,280 rows)
- `dim_date.csv`, `dim_department.csv`, `dim_surgeon.csv`,
  `dim_anesthesiologist.csv`, `dim_nursing_team.csv`,
  `dim_operating_room.csv`, `dim_procedure.csv`

Alternatively use `power_query.m` (Transform data → Blank Query → Advanced
Editor) and set `FolderPath` to this folder's path on your machine.

## 2. Create relationships (Model view)

| From (fact_surgeries) | To | Cardinality |
|---|---|---|
| `date_key` | `dim_date[date_key]` | many-to-one |
| `department` | `dim_department[department]` | many-to-one |
| `surgeon_id` | `dim_surgeon[surgeon_id]` | many-to-one |
| `anesthesiologist_id` | `dim_anesthesiologist[anesthesiologist_id]` | many-to-one |
| `nursing_team_id` | `dim_nursing_team[nursing_team_id]` | many-to-one |
| `operating_room` | `dim_operating_room[operating_room]` | many-to-one |

Mark `dim_date` as the date table (Table tools → Mark as date table → `date`).
Hide the ID/key columns in fact_surgeries from report view.

## 3. Add the measures

Open `measures.dax` and add each measure (Modeling → New measure), or paste
the whole file into Tabular Editor. Format rates as %, delays as 0.0,
money as currency.

## 4. Apply the theme

View → Themes → Browse for themes → `theme.json`.

## 5. Build four report pages

**Page 1 — Executive overview**
Cards: Scheduled, Completed, Cancelled, Cancellation Rate, Avg Start Delay,
Complication Rate. Stacked column: `dim_date[year_month]` × Completed +
Cancelled. Line: Cancellation Rate by month. Slicers: department, urgency.

**Page 2 — Cancellations**
Bar: cancelled cases by `cancellation_reason`. Bar: by `cancellation_timing`.
Matrix: department × urgency with Cancellation Rate (conditional formatting).
Card: Cancellation Sunk Cost USD.

**Page 3 — Staff performance**
Table: surgeon, department, Scheduled, Cancellation Rate, Avg Start Delay,
Duration Ratio, Complication Rate, Avg LOS, Readmission Rate.
Same table for anesthesiologists and nursing teams on separate visuals.
Scatter: Scheduled (x) vs Cancellation Rate (y), one point per surgeon.

**Page 4 — Operating rooms & quality**
Bar: OR Occupied Minutes by operating_room. Line: Cancellation Rate MoM (pp).
Cards: Avg Length of Stay, Readmission Rate, Profit USD.

## 6. Publish

File → Save as `hospital_operations_analytics.pbix`, then Publish to the
Power BI service if you have a workspace. The data is synthetic (fictional
hospital), so keep the synthetic-data note on page 1 as a text box.
