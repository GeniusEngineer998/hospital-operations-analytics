"""Build the Excel workbook with live-formula KPIs, summaries, staff
performance, cancellation analysis, charts and raw data."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
NAVY, TEAL, LIGHT, RED = "14406B", "1B998B", "EAF1F8", "D64545"
HEADER = PatternFill("solid", fgColor=NAVY)
HEADER_FONT = Font(color="FFFFFF", bold=True)
TITLE_FONT = Font(color=NAVY, bold=True, size=15)
KPI_FONT = Font(color=NAVY, bold=True, size=12)
MONEY, PCT, NUM, DEC = '#,##0', '0.0%', '#,##0', '0.00'


def write_table(ws, df, start_row=1, money=(), pct=(), dec=()):
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(row=start_row, column=j, value=col)
        c.fill, c.font = HEADER, HEADER_FONT
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, (col, v) in enumerate(zip(df.columns, row), 1):
            c = ws.cell(row=i, column=j, value=v)
            c.number_format = MONEY if col in money else PCT if col in pct else \
                DEC if col in dec else NUM if isinstance(v, (int, float)) else 'General'
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1).coordinate
    ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(df.columns))}{start_row + len(df)}"
    for j, col in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(j)].width = max(13, min(30, len(str(col)) + 4))
    return start_row + len(df)


def main():
    P = ROOT / "data/processed"
    monthly = pd.read_csv(P / "monthly_summary.csv")
    dept = pd.read_csv(P / "department_summary.csv")
    reasons = pd.read_csv(P / "cancellation_reasons.csv")
    timing = pd.read_csv(P / "cancellation_timing.csv")
    surgeons = pd.read_csv(P / "staff_surgeons.csv")
    anesth = pd.read_csv(P / "staff_anesthesiologists.csv")
    nursing = pd.read_csv(P / "staff_nursing_teams.csv")
    oru = pd.read_csv(P / "or_utilization.csv")
    raw = pd.read_csv(ROOT / "data/raw/surgeries.csv")
    wb = Workbook()

    # Monthly first (Dashboard formulas reference it): A month B scheduled C completed D cancelled
    ws = wb.active; ws.title = "Monthly_Summary"
    m = monthly[["year_month", "scheduled", "completed", "cancelled",
                 "avg_start_delay_min", "complication_rate", "avg_length_of_stay_days",
                 "readmission_rate", "revenue_usd", "cost_usd", "profit_usd"]].copy()
    m = m.rename(columns={"revenue_usd": "revenue_usd", "cost_usd": "cost_usd"})
    last = write_table(ws, m.round(2), money=("revenue_usd", "cost_usd", "profit_usd"),
                       pct=("complication_rate", "readmission_rate"),
                       dec=("avg_start_delay_min", "avg_length_of_stay_days"))
    for col, head, formula in [("L", "cancellation_rate", "=IF(B{r}=0,0,D{r}/B{r})"),
                               ("M", "completion_rate", "=IF(B{r}=0,0,C{r}/B{r})")]:
        c = ws[f"{col}1"]; c.value, c.fill, c.font = head, HEADER, HEADER_FONT
        ws.column_dimensions[col].width = 19
        for r in range(2, last + 1):
            cell = ws[f"{col}{r}"]; cell.value = formula.format(r=r); cell.number_format = PCT
    ws.conditional_formatting.add(f"L2:L{last}", ColorScaleRule(
        start_type="min", start_color="63BE7B", end_type="max", end_color="F8696B"))

    dash = wb.create_sheet("Dashboard", 0)
    dash.sheet_properties.tabColor = TEAL
    dash["A1"] = "Hospital Operations Analytics — 2025 (synthetic data)"
    dash["A1"].font = TITLE_FONT
    dash["A2"] = "Fictional hospital, realistic synthetic data. KPIs are live formulas over Monthly_Summary."
    kpis = [("Scheduled surgeries", "=SUM(Monthly_Summary!B2:B13)", NUM),
            ("Completed surgeries", "=SUM(Monthly_Summary!C2:C13)", NUM),
            ("Cancelled surgeries", "=SUM(Monthly_Summary!D2:D13)", NUM),
            ("Cancellation rate", "=B6/B4", PCT),
            ("Completion rate", "=B5/B4", PCT),
            ("Revenue (USD)", "=SUM(Monthly_Summary!I2:I13)", MONEY),
            ("Profit (USD)", "=SUM(Monthly_Summary!K2:K13)", MONEY)]
    dash["A3"], dash["B3"] = "KPI", "Value"
    for cell in ("A3", "B3"):
        dash[cell].fill, dash[cell].font = HEADER, HEADER_FONT
    for i, (label, formula, fmt) in enumerate(kpis, 4):
        dash.cell(row=i, column=1, value=label)
        v = dash.cell(row=i, column=2, value=formula)
        v.number_format, v.font = fmt, KPI_FONT
        v.fill = PatternFill("solid", fgColor=LIGHT)
    dash.column_dimensions["A"].width = 30; dash.column_dimensions["B"].width = 22
    line = LineChart(); line.title = "Completed vs cancelled by month"
    for col in (3, 4):
        line.add_data(Reference(ws, min_col=col, min_row=1, max_row=last), titles_from_data=True)
    line.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
    line.height, line.width = 8, 17
    dash.add_chart(line, "A12")

    ws = wb.create_sheet("Department_Summary")
    cols = ["department", "scheduled", "completed", "cancelled", "cancellation_rate",
            "avg_start_delay_min", "duration_ratio", "complication_rate",
            "avg_length_of_stay_days", "readmission_rate", "revenue_usd", "profit_usd"]
    last_d = write_table(ws, dept[cols].round(3), money=("revenue_usd", "profit_usd"),
                         pct=("cancellation_rate", "complication_rate", "readmission_rate"),
                         dec=("avg_start_delay_min", "duration_ratio", "avg_length_of_stay_days"))
    ws.conditional_formatting.add(f"E2:E{last_d}", ColorScaleRule(
        start_type="min", start_color="63BE7B", end_type="max", end_color="F8696B"))
    bar = BarChart(); bar.title = "Cancelled surgeries by department"
    bar.add_data(Reference(ws, min_col=4, min_row=1, max_row=last_d), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last_d))
    bar.height, bar.width = 8, 16; ws.add_chart(bar, f"A{last_d + 3}")

    ws = wb.create_sheet("Cancellation_Analysis")
    ws["A1"] = "Cancellation reasons"; ws["A1"].font = TITLE_FONT
    write_table(ws, reasons.round(3), start_row=2, money=("sunk_cost_usd",),
                pct=("share_of_cancellations",))
    r2 = 2 + len(reasons) + 2
    ws.cell(row=r2, column=1, value="Cancellation timing").font = TITLE_FONT
    write_table(ws, timing.round(3), start_row=r2 + 1, pct=("share_of_cancellations",))
    bar = BarChart(); bar.type = "bar"; bar.title = "Cancelled cases by reason"
    bar.add_data(Reference(ws, min_col=2, min_row=2, max_row=2 + len(reasons)), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=3, max_row=2 + len(reasons)))
    bar.height, bar.width = 9, 17; ws.add_chart(bar, "E2")

    staff_cols = ["scheduled", "completed", "cancelled", "cancellation_rate",
                  "avg_start_delay_min", "duration_ratio", "complication_rate",
                  "avg_length_of_stay_days", "readmission_rate", "revenue_usd", "profit_usd"]
    for title, frame, id_cols in [
            ("Staff_Surgeons", surgeons, ["surgeon_id", "surgeon", "department"]),
            ("Staff_Anesthesiologists", anesth, ["anesthesiologist_id", "anesthesiologist"]),
            ("Staff_Nursing_Teams", nursing, ["nursing_team_id", "nursing_team"])]:
        ws = wb.create_sheet(title)
        last_s = write_table(ws, frame[id_cols + staff_cols].round(3),
                             money=("revenue_usd", "profit_usd"),
                             pct=("cancellation_rate", "complication_rate", "readmission_rate"),
                             dec=("avg_start_delay_min", "duration_ratio", "avg_length_of_stay_days"))
        col = get_column_letter(len(id_cols) + 4)  # cancellation_rate
        ws.conditional_formatting.add(f"{col}2:{col}{last_s}", ColorScaleRule(
            start_type="min", start_color="63BE7B", end_type="max", end_color="F8696B"))

    ws = wb.create_sheet("OR_Utilization")
    write_table(ws, oru.round(3), pct=("utilization_rate",))

    ws = wb.create_sheet("Raw_Data")
    write_table(ws, raw, money=("revenue_usd", "cost_usd", "profit_usd"))

    ws = wb.create_sheet("README", 0)
    ws.sheet_properties.tabColor = NAVY
    lines = ["Hospital Operations Analytics — Excel workbook",
             "Fictional hospital, realistic SYNTHETIC data for 2025 (seed 7).",
             "No real patients, staff or hospital results are represented.", "",
             "Sheets:",
             "Dashboard                 live-formula KPIs + monthly chart",
             "Monthly_Summary           completed/cancelled by month; rates are live formulas",
             "Department_Summary        department performance and quality indicators",
             "Cancellation_Analysis     reasons, timing, sunk cost",
             "Staff_Surgeons            surgeon volume, cancellation, delay, duration, quality",
             "Staff_Anesthesiologists   anesthesiologist performance",
             "Staff_Nursing_Teams       nursing team performance",
             "OR_Utilization            operating-room utilization by month",
             "Raw_Data                  full synthetic surgery-level dataset", "",
             "Staff comparisons need case-mix context (department, urgency, ASA, complexity).",
             "Author: Mahmoud."]
    for i, text in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=text)
        if i == 1: c.font = TITLE_FONT
    ws.column_dimensions["A"].width = 100

    out = ROOT / "excel/hospital_operations_analysis.xlsx"
    out.parent.mkdir(exist_ok=True); wb.save(out)
    print("Wrote", out)


if __name__ == "__main__":
    main()
