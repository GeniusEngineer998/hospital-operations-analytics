# Methodology

## Synthetic data generation (`src/generate_data.py`, seed 7)

Every scheduled surgery in 2025 is generated individually. Department
parameters control volume share, base cancellation probability, complication
probability, procedure mix, planned duration, length of stay and revenue.
Staff members (32 surgeons, 14 anesthesiologists, 10 nursing teams, all
fictional) have individual cancellation, speed, delay and complication factors.

Patterns baked in, based on how surgical services actually behave:

- **Seasonality:** winter illness and bed pressure raise cancellations in
  Nov–Feb; elective volume peaks in summer.
- **Weekday effect:** Monday lists suffer weekend emergency backlog (higher
  cancellation and start delay); weekends are urgent/emergency-heavy.
- **Urgency:** elective cases cancel far more than urgent/emergency cases,
  which are protected and displace elective lists.
- **Patient risk:** older age bands and higher ASA scores raise cancellation,
  complication, length-of-stay and readmission probabilities.
- **Cancellation reasons** are drawn conditionally (e.g. illness weight rises
  in winter; "emergency took priority" mainly hits elective cases), with a
  realistic timing distribution skewed to same-day cancellations.

## Analysis definitions

- Cancellation rate = cancelled / scheduled; completion rate = completed / scheduled.
- Duration ratio = mean actual / mean planned duration (completed cases).
- OR utilization = (actual duration + 30-min turnover) / (operating days × 12 h).
- Quality rates (complication, readmission) and LOS use completed cases only.
- Staff metrics are unadjusted; case-mix (department, urgency, ASA, complexity)
  differs, so comparisons belong within department and with clinical context.

## Toolchain consistency

One dataset feeds every output: Pandas summaries, SQL queries on `hospital.db`,
Excel live formulas, the HTML dashboard's embedded aggregates, the Power BI
star schema, charts and the report. `python run_all.py` regenerates all of
them deterministically; headline numbers match across outputs by construction.

## Power BI package

`powerbi/` contains a star schema (fact + dimensions as CSV), DAX measures,
a Power Query (M) template and a theme. It is deliberately not a fabricated
`.pbix` binary; `powerbi/README.md` gives exact import, relationship and
visual-layout steps for Power BI Desktop.

## Limitations

Synthetic patterns, not measured performance. No waiting-list, referral,
session-level staffing cost, payer mix or patient-reported data. Finances are
simplified. Staff comparisons are not risk-adjusted.
