"""Build the Power BI-ready star-schema package (CSV tables + DAX + Power
Query + theme). This is intentionally NOT a fake .pbix binary: Mahmoud opens
Power BI Desktop, imports these tables and pastes the measures."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi"


def main():
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(ROOT / "data/raw/surgeries.csv", parse_dates=["date"])
    fact = df.copy()
    fact["date_key"] = fact.date.dt.strftime("%Y%m%d").astype(int)
    fact["is_completed"] = (fact.status == "Completed").astype(int)
    fact["is_cancelled"] = (fact.status == "Cancelled").astype(int)
    fact["occupied_minutes"] = fact.actual_duration_min.fillna(0) + fact.is_completed * 30
    fact_cols = ["case_id", "date_key", "year_month", "department", "procedure", "urgency",
                 "operating_room", "surgeon_id", "anesthesiologist_id", "nursing_team_id",
                 "patient_age_band", "patient_gender", "asa_score", "complexity", "status",
                 "cancellation_reason", "cancellation_timing", "planned_duration_min",
                 "actual_duration_min", "start_delay_min", "complication",
                 "length_of_stay_days", "readmission_30d", "revenue_usd", "cost_usd",
                 "profit_usd", "is_completed", "is_cancelled", "occupied_minutes"]
    fact[fact_cols].to_csv(OUT / "fact_surgeries.csv", index=False)

    dates = pd.DataFrame({"date": pd.date_range("2025-01-01", "2025-12-31")})
    dates["date_key"] = dates.date.dt.strftime("%Y%m%d").astype(int)
    dates["year"], dates["month"] = dates.date.dt.year, dates.date.dt.month
    dates["month_name"] = dates.date.dt.strftime("%B")
    dates["year_month"] = dates.date.dt.strftime("%Y-%m")
    dates["weekday"] = dates.date.dt.day_name()
    dates["is_weekend"] = (dates.date.dt.weekday >= 5).astype(int)
    dates["date"] = dates.date.dt.date
    dates.to_csv(OUT / "dim_date.csv", index=False)

    df[["department"]].drop_duplicates().sort_values("department") \
        .to_csv(OUT / "dim_department.csv", index=False)
    df[["surgeon_id", "surgeon", "department"]].drop_duplicates() \
        .sort_values("surgeon_id").to_csv(OUT / "dim_surgeon.csv", index=False)
    df[["anesthesiologist_id", "anesthesiologist"]].drop_duplicates() \
        .sort_values("anesthesiologist_id").to_csv(OUT / "dim_anesthesiologist.csv", index=False)
    df[["nursing_team_id", "nursing_team"]].drop_duplicates() \
        .sort_values("nursing_team_id").to_csv(OUT / "dim_nursing_team.csv", index=False)
    df[["operating_room"]].drop_duplicates().sort_values("operating_room") \
        .to_csv(OUT / "dim_operating_room.csv", index=False)
    df[["department", "procedure"]].drop_duplicates().sort_values(["department", "procedure"]) \
        .to_csv(OUT / "dim_procedure.csv", index=False)

    (OUT / "measures.dax").write_text(MEASURES)
    (OUT / "power_query.m").write_text(POWER_QUERY)
    (OUT / "theme.json").write_text(json.dumps(THEME, indent=2))
    print(f"Wrote Power BI package to {OUT} (fact rows: {len(fact):,})")


MEASURES = """// Hospital Operations Analytics — DAX measures
// Paste into Power BI Desktop: Modeling > New measure (one at a time),
// or use Tabular Editor to add them all at once. Table name: fact_surgeries

Scheduled Surgeries = COUNTROWS ( fact_surgeries )

Completed Surgeries = SUM ( fact_surgeries[is_completed] )

Cancelled Surgeries = SUM ( fact_surgeries[is_cancelled] )

Cancellation Rate =
DIVIDE ( [Cancelled Surgeries], [Scheduled Surgeries] )

Completion Rate =
DIVIDE ( [Completed Surgeries], [Scheduled Surgeries] )

Avg Start Delay (min) =
CALCULATE ( AVERAGE ( fact_surgeries[start_delay_min] ),
            fact_surgeries[status] = "Completed" )

Duration Ratio =
DIVIDE (
    CALCULATE ( AVERAGE ( fact_surgeries[actual_duration_min] ),
                fact_surgeries[status] = "Completed" ),
    CALCULATE ( AVERAGE ( fact_surgeries[planned_duration_min] ),
                fact_surgeries[status] = "Completed" ) )

Complication Rate =
CALCULATE ( AVERAGE ( fact_surgeries[complication] ),
            fact_surgeries[status] = "Completed" )

Avg Length of Stay (days) =
CALCULATE ( AVERAGE ( fact_surgeries[length_of_stay_days] ),
            fact_surgeries[status] = "Completed" )

Readmission Rate =
CALCULATE ( AVERAGE ( fact_surgeries[readmission_30d] ),
            fact_surgeries[status] = "Completed" )

Revenue USD = SUM ( fact_surgeries[revenue_usd] )

Cost USD = SUM ( fact_surgeries[cost_usd] )

Profit USD = SUM ( fact_surgeries[profit_usd] )

Cancellation Sunk Cost USD =
CALCULATE ( SUM ( fact_surgeries[cost_usd] ),
            fact_surgeries[status] = "Cancelled" )

OR Occupied Minutes = SUM ( fact_surgeries[occupied_minutes] )

Cancellation Rate MoM (pp) =
VAR CurrentRate = [Cancellation Rate]
VAR PrevRate =
    CALCULATE ( [Cancellation Rate],
                DATEADD ( dim_date[date], -1, MONTH ) )
RETURN
    IF ( NOT ISBLANK ( PrevRate ), CurrentRate - PrevRate )
"""

POWER_QUERY = """// Hospital Operations Analytics — Power Query (M)
// In Power BI Desktop: Transform data > New Source > Blank Query,
// open Advanced Editor, paste this, then set FolderPath to the powerbi folder.
// Repeat per table by changing FileName, or use Get Data > Text/CSV per file.

let
    FolderPath = "C:\\hospital-operations-analytics\\powerbi\\",
    FileName = "fact_surgeries.csv",
    Source = Csv.Document(
        File.Contents(FolderPath & FileName),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"date_key", Int64.Type}, {"planned_duration_min", Int64.Type},
        {"actual_duration_min", type number}, {"start_delay_min", type number},
        {"revenue_usd", type number}, {"cost_usd", type number},
        {"profit_usd", type number}, {"is_completed", Int64.Type},
        {"is_cancelled", Int64.Type}})
in
    Typed
"""

THEME = {
    "name": "Hospital Operations",
    "dataColors": ["#14406B", "#1B998B", "#F2A541", "#D64545", "#5B8DB8", "#8A94A6"],
    "background": "#FFFFFF", "foreground": "#1A2A3A", "tableAccent": "#14406B",
    "visualStyles": {"*": {"*": {"fontSize": [{"value": 11}]}}},
}

if __name__ == "__main__":
    main()
