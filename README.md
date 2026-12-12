# Hospital Operations Analytics 🏥
### Completed vs cancelled surgeries, cancellation drivers, and full staff performance over one year

An end-to-end data analysis project for a fictional hospital, built on realistic
**synthetic data**: 18,280 scheduled surgeries in 2025 across 8 departments,
10 operating rooms, 32 surgeons, 14 anesthesiologists and 10 nursing teams.

> ⚠️ **Synthetic data:** the hospital, staff names, patients and results are
> invented for portfolio purposes (Python, fixed seed 7). Nothing here describes
> a real hospital or clinician.

## Key findings

| KPI | Value |
|---|---:|
| Scheduled surgeries (2025) | **18,280** |
| Completed | **16,371 (89.6%)** |
| Cancelled | **1,909 (10.4%)** |
| Top cancellation reason | **Patient illness / infection** — 495 cases (25.9%) |
| Highest cancellation department | **Ophthalmology** — 14.2% |
| Lowest cancellation department | **Neurosurgery** — 7.7% |
| Elective cancellation rate | **14.1%** (vs 1.0% emergency) |
| Worst weekday | **Monday** — 13.8% cancelled |
| Same-day / in-OR cancellations | **37.4%** of all cancellations |
| Complication rate (completed) | **3.9%** |
| Average length of stay | **3.14 days** |
| 30-day readmission | **3.3%** |
| Average start delay | **14.7 minutes** |
| OR utilization | **~84%** of a 12-hour operating day |
| Revenue / profit | **$154.4m / $37.1m** |

![Monthly completed vs cancelled](reports/figures/01_monthly_completed_cancelled.png)
![Cancellation by department](reports/figures/02_cancellation_by_department.png)
![Cancellation reasons](reports/figures/03_cancellation_reasons.png)

Full analysis: [`reports/hospital_operations_report.md`](reports/hospital_operations_report.md)
· [PDF version](reports/hospital_operations_report.pdf)

## What's inside

```
hospital-operations-analytics/
├── dashboard/index.html              # Interactive English dashboard (offline, filters)
├── data/
│   ├── raw/surgeries.csv             # 18,280 synthetic surgery-level records
│   └── processed/                    # monthly / department / reasons / timing /
│                                     # staff / urgency / weekday / OR summaries
├── hospital.db                       # SQLite database (same data)
├── sql/
│   ├── schema.sql                    # Table + indexes
│   └── queries.sql                   # 12 analytical queries
├── excel/hospital_operations_analysis.xlsx
│                                     # Live-formula KPIs, staff sheets, charts, raw data
├── powerbi/                          # Power BI-ready star schema + DAX + Power Query
│                                     # (model package, not a binary .pbix — see powerbi/README.md)
├── notebooks/hospital_analysis.ipynb
├── reports/
│   ├── hospital_operations_report.md # Detailed English report
│   ├── hospital_operations_report.pdf
│   ├── linkedin_post.md              # Ready post (English + Arabic)
│   └── figures/                      # 7 charts (PNG)
├── src/
│   ├── generate_data.py              # Synthetic data generation (Pandas/NumPy)
│   ├── build_sql.py                  # SQLite build + query verification
│   ├── analysis.py                   # Report (Markdown + PDF)
│   ├── build_charts.py               # Matplotlib figures
│   ├── build_excel.py                # openpyxl workbook
│   ├── build_dashboard.py            # HTML dashboard
│   └── build_powerbi.py              # Star-schema CSVs + DAX
├── docs/data_dictionary.md
├── docs/methodology.md
├── run_all.py                        # Regenerate everything
└── requirements.txt
```

## How to run

```bash
cd hospital-operations-analytics
pip install -r requirements.txt
python run_all.py
```

Then open `dashboard/index.html`, explore the Excel workbook, read the PDF
report, or query the database:

```bash
sqlite3 hospital.db < sql/queries.sql
```

For Power BI Desktop, follow [`powerbi/README.md`](powerbi/README.md) — import
the star-schema CSVs, create the listed relationships, paste the DAX measures,
and build the four report pages from the layout guide (about 10 minutes).

## Questions this project answers

1. How many surgeries were completed vs cancelled, and how does that vary by month?
2. Why are surgeries cancelled, and how late do cancellations happen?
3. Which departments cancel most, and is that case-mix or operations?
4. How do surgeons, anesthesiologists and nursing teams perform over a full year
   (volume, cancellation, delay, duration vs plan, complications, LOS, readmission)?
5. How utilized are the operating rooms, and where is the financial waste?
6. What should management fix first, in priority order?

## Tech stack

Python · Pandas · NumPy · SQL (SQLite) · Excel (openpyxl formulas & charts) ·
Power BI (star schema, DAX, Power Query) · HTML/CSS/JavaScript dashboard ·
Matplotlib · ReportLab (PDF) · Jupyter

## Author

**Mahmoud** — data analysis portfolio project.

## License

MIT — see [`LICENSE`](LICENSE).
