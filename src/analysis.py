"""Analyse the synthetic hospital dataset; write the detailed English report
as Markdown and PDF (reports/hospital_operations_report.md / .pdf)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data/processed"


def pct(x, d=1): return f"{100*x:.{d}f}%"
def money(x): return f"${x/1e6:,.1f}m"


def table(df, cols, headers=None):
    headers = headers or cols
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        vals = [str(getattr(r, c)) if hasattr(r, c) else str(r[cols.index(c)]) for c in cols]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main():
    df = pd.read_csv(ROOT / "data/raw/surgeries.csv")
    monthly = pd.read_csv(P / "monthly_summary.csv")
    dept = pd.read_csv(P / "department_summary.csv")
    reasons = pd.read_csv(P / "cancellation_reasons.csv")
    timing = pd.read_csv(P / "cancellation_timing.csv")
    surgeons = pd.read_csv(P / "staff_surgeons.csv")
    anesth = pd.read_csv(P / "staff_anesthesiologists.csv")
    nursing = pd.read_csv(P / "staff_nursing_teams.csv")
    oru = pd.read_csv(P / "or_utilization.csv")
    urgency = pd.read_csv(P / "urgency_summary.csv")
    weekday = pd.read_csv(P / "weekday_summary.csv")

    sched, comp_n, canc_n = len(df), (df.status == "Completed").sum(), (df.status == "Cancelled").sum()
    rate = canc_n / sched
    comp = df[df.status == "Completed"]; canc = df[df.status == "Cancelled"]
    top_reason = reasons.iloc[0]
    worst_dept, best_dept = dept.iloc[0], dept.iloc[-1]
    worst_month = monthly.loc[monthly.cancellation_rate.idxmax()]
    best_month = monthly.loc[monthly.cancellation_rate.idxmin()]
    monday = weekday[weekday.weekday == "Monday"].iloc[0]
    elective = urgency[urgency.urgency == "Elective"].iloc[0]
    same_day = timing[timing.cancellation_timing.isin(
        ["Same day, before OR", "In operating room"])].share_of_cancellations.sum()
    or_avg = oru.groupby("operating_room").utilization_rate.mean()
    sunk = canc.cost_usd.sum()
    lost_rev_est = canc_n * comp.revenue_usd.mean()

    def staff_table(frame, name_cols):
        f = frame.copy()
        f["cancellation_rate"] = f.cancellation_rate.map(lambda x: pct(x))
        f["complication_rate"] = f.complication_rate.map(lambda x: pct(x))
        f["readmission_rate"] = f.readmission_rate.map(lambda x: pct(x))
        f["avg_start_delay_min"] = f.avg_start_delay_min.map(lambda x: f"{x:.1f}")
        f["duration_ratio"] = f.duration_ratio.map(lambda x: f"{x:.2f}x")
        f["avg_length_of_stay_days"] = f.avg_length_of_stay_days.map(lambda x: f"{x:.2f}")
        cols = name_cols + ["scheduled", "completed", "cancelled", "cancellation_rate",
                            "avg_start_delay_min", "duration_ratio", "complication_rate",
                            "avg_length_of_stay_days", "readmission_rate"]
        heads = [c.replace("_", " ").title() for c in cols]
        return table(f[cols], cols, heads)

    dept_t = dept.copy()
    for c in ("cancellation_rate", "complication_rate", "readmission_rate"):
        dept_t[c] = dept_t[c].map(lambda x: pct(x))
    dept_t["avg_start_delay_min"] = dept_t.avg_start_delay_min.map(lambda x: f"{x:.1f}")
    dept_t["avg_length_of_stay_days"] = dept_t.avg_length_of_stay_days.map(lambda x: f"{x:.2f}")
    dept_t["revenue_usd"] = dept_t.revenue_usd.map(money)
    dept_t["profit_usd"] = dept_t.profit_usd.map(money)

    reason_t = reasons.copy()
    reason_t["share_of_cancellations"] = reason_t.share_of_cancellations.map(lambda x: pct(x))
    reason_t["sunk_cost_usd"] = reason_t.sunk_cost_usd.map(lambda x: f"${x:,.0f}")

    high_vol = surgeons.iloc[0]
    low_canc_surg = surgeons.loc[surgeons.cancellation_rate.idxmin()]
    high_canc_surg = surgeons.loc[surgeons.cancellation_rate.idxmax()]

    report = f"""# Hospital Operations Analytics — Detailed Report (2025)

**Author:** Mahmoud

> **Synthetic data notice:** This report analyses a fictional hospital using
> realistic synthetic data generated with Python (fixed seed 7). Staff names,
> patients and results are invented for portfolio purposes and do not describe
> any real hospital, clinician or patient.

## Executive summary

In 2025 the hospital scheduled **{sched:,} surgeries**, completed
**{comp_n:,} ({pct(comp_n/sched)})** and cancelled **{canc_n:,} ({pct(rate)})**.
Cancellations are concentrated in elective work ({pct(elective.cancellation_rate)}
of elective cases), on Mondays ({pct(monday.cancellation_rate)}), and in the
winter months (worst month: {worst_month.year_month} at
{pct(worst_month.cancellation_rate)}; best: {best_month.year_month} at
{pct(best_month.cancellation_rate)}). The single largest cancellation reason is
**{top_reason.cancellation_reason.lower()}** ({int(top_reason.cancelled_cases):,} cases,
{pct(top_reason.share_of_cancellations)} of all cancellations), followed by bed
availability and emergency cases taking priority. {pct(same_day)} of cancellations
happen on the day of surgery or in the operating room, which is where the
operational and financial waste is greatest: cancelled cases still consumed
**${sunk:,.0f}** in preparation costs, and the revenue at risk is roughly
**{money(lost_rev_est)}** at average completed-case revenue (an upper-bound
estimate, since many cancelled patients are rescheduled).

Quality indicators for completed cases: complication rate
{pct(comp.complication.mean())}, average length of stay
{comp.length_of_stay_days.mean():.2f} days, 30-day readmission
{pct(comp.readmission_30d.mean())}, and average start delay
{comp.start_delay_min.mean():.1f} minutes. Operating rooms ran at about
{pct(or_avg.mean(), 0)} average utilization of a 12-hour operating day.

## Data and methods

- **Dataset:** {sched:,} surgery-level records for 1 Jan – 31 Dec 2025 across
  8 departments, 10 operating rooms, 32 surgeons, 14 anesthesiologists and
  10 nursing teams. Fields include urgency, ASA score, complexity, patient age
  band and gender, planned vs actual duration, start delay, cancellation reason
  and timing, complications, length of stay, 30-day readmission, revenue and cost.
- **Generation:** Python + NumPy with route-like department parameters,
  seasonality (winter illness and bed pressure, summer elective peak), weekday
  effects (Monday backlog, quiet weekends), urgency mix and staff-level
  variation. See `docs/methodology.md`.
- **Analysis:** Pandas aggregations mirrored in SQL (`sql/queries.sql` against
  `hospital.db`), an Excel workbook with live formulas, an interactive HTML
  dashboard and a Power BI star-schema package. Headline numbers are identical
  across all outputs because they derive from the same dataset.
- **Definitions:** cancellation rate = cancelled / scheduled. OR utilization =
  (actual duration + 30-minute turnover) / (operating days x 12 hours).
  Duration ratio = average actual / average planned duration for completed cases.

## Completed vs cancelled surgeries

![Monthly completed vs cancelled](figures/01_monthly_completed_cancelled.png)

Elective surgery drives the cancellation problem: {int(elective.cancelled):,} of
{canc_n:,} cancellations ({pct(elective.cancelled/canc_n)}) were elective cases,
cancelled at {pct(elective.cancellation_rate)}, versus
{pct(urgency[urgency.urgency=='Urgent'].iloc[0].cancellation_rate)} for urgent and
{pct(urgency[urgency.urgency=='Emergency'].iloc[0].cancellation_rate)} for emergency
cases. This is expected — emergencies are protected and displace elective lists —
but it means elective patients bear almost all of the disruption and waiting-list
harm. Volume peaks in July while cancellation risk peaks in November-February,
so winter capacity planning matters more than summer volume planning.

![Cancellation by weekday](figures/07_cancellation_by_weekday.png)

Monday is the worst weekday ({pct(monday.cancellation_rate)} cancelled, average
start delay {monday.avg_start_delay_min:.1f} minutes): weekend emergency admissions
compete for beds and theatre time with the Monday elective list. Protecting
Monday elective capacity, or deliberately scheduling fewer high-risk elective
cases on Mondays, is a low-cost improvement.

## Cancellation reasons and timing

![Cancellation reasons](figures/03_cancellation_reasons.png)

{table(reason_t, ["cancellation_reason", "cancelled_cases", "share_of_cancellations", "sunk_cost_usd"],
       ["Reason", "Cancelled cases", "Share", "Sunk cost"])}

Three reason groups dominate. **Patient-related** reasons (illness/infection,
fasting/pre-op instructions, declined/no-show) account for about half of
cancellations and are partly preventable with pre-assessment screening 7-14 days
before surgery, reminder calls/messages and clear fasting instructions.
**Capacity** reasons (no ICU/ward bed, emergency priority, blood products) are
about a third and point to bed management and protected elective capacity.
**Staff/equipment/admin** reasons are the remainder and are the most directly
manageable through rostering discipline and list validation.

![Cancellation timing](figures/04_cancellation_timing.png)

{pct(same_day)} of cancellations occur on the day of surgery or after the patient
reaches the operating room. Late cancellations waste theatre slots that cannot
be backfilled, waste preparation cost, and are the worst experience for patients
who have fasted and travelled. Moving detection earlier — pre-assessment,
48-hour confirmation calls, bed forecasting — converts same-day cancellations
into reschedulable slots.

## Department performance

![Cancellation by department](figures/02_cancellation_by_department.png)

{table(dept_t, ["department", "scheduled", "completed", "cancelled", "cancellation_rate",
                "avg_start_delay_min", "complication_rate", "avg_length_of_stay_days",
                "readmission_rate", "revenue_usd", "profit_usd"],
       ["Department", "Scheduled", "Completed", "Cancelled", "Cancel rate", "Avg delay (min)",
        "Complications", "Avg LOS (days)", "Readmission", "Revenue", "Profit"])}

**{worst_dept.department}** has the highest cancellation rate
({pct(worst_dept.cancellation_rate)}): short, high-volume elective procedures are
the easiest to cancel and the most exposed to patient-related reasons, so list
overbooking and standby patients would help here. **{best_dept.department}**
({pct(best_dept.cancellation_rate)}) and Cardiac Surgery cancel least, consistent
with urgent case-mix and protected capacity. Complication and length-of-stay
differences mainly reflect case complexity (Cardiac Surgery and Neurosurgery
highest), not department quality in isolation. Gynecology and Neurosurgery show
the longest average start delays, suggesting list-start discipline and
anesthetic/turnover bottlenecks worth a focused review.

## Staff performance — full year

> **Case-mix caveat:** staff work in different departments with different
> urgency, ASA and complexity mixes. Cancellation, complication and readmission
> rates must be interpreted within department and alongside case-mix; these
> tables are for operational review and support, not unfair league-table ranking.

### Surgeons (32)

![Surgeon cancellation rate](figures/05_surgeon_cancellation_rate.png)

Highest volume: {high_vol.surgeon} ({high_vol.department}) with
{int(high_vol.scheduled):,} scheduled cases. Lowest cancellation rate:
{low_canc_surg.surgeon} ({low_canc_surg.department},
{pct(low_canc_surg.cancellation_rate)}); highest:
{high_canc_surg.surgeon} ({high_canc_surg.department},
{pct(high_canc_surg.cancellation_rate)}). Duration ratios above 1.05x indicate
lists that systematically overrun their planned time and should be re-planned
with realistic durations rather than blamed on the surgeon.

{staff_table(surgeons, ["surgeon", "department"])}

### Anesthesiologists (14)

{staff_table(anesth, ["anesthesiologist"])}

Anesthesiologist-level differences in start delay are operationally useful:
persistent high delay usually reflects pre-op assessment flow, parallel
induction availability or list allocation rather than individual performance,
and should trigger process review first.

### Nursing teams (10)

{staff_table(nursing, ["nursing_team"])}

Nursing teams rotate across departments in this dataset, so their case-mix is
more comparable than surgeons'. Delay and complication variation between teams
is a signal to examine turnover practice, staffing ratios and equipment
preparation checklists.

## Operating-room utilization

![OR utilization](figures/06_or_utilization.png)

Average utilization is {pct(or_avg.mean(), 0)} of a 12-hour day, ranging from
{pct(or_avg.min(), 0)} ({or_avg.idxmin()}) to {pct(or_avg.max(), 0)}
({or_avg.idxmax()}). High average utilization with a {pct(rate)} cancellation
rate is the classic sign of an over-committed elective schedule: theatres look
busy, but patients are cancelled late. A small amount of protected slack for
emergencies typically reduces cancellations more than it reduces throughput.

## Quality and safety indicators

Completed-case complication rate is {pct(comp.complication.mean())} overall and
rises with urgency (elective
{pct(comp[comp.urgency=='Elective'].complication.mean())}, urgent
{pct(comp[comp.urgency=='Urgent'].complication.mean())}, emergency
{pct(comp[comp.urgency=='Emergency'].complication.mean())}) and ASA score, as
expected clinically. Average length of stay is {comp.length_of_stay_days.mean():.2f}
days and 30-day readmission is {pct(comp.readmission_30d.mean())}; both are
materially higher after a complication, which is where quality improvement has
the largest bed-day payoff. These indicators should be risk-adjusted before any
external comparison.

## Financial impact

Completed surgery generated {money(comp.revenue_usd.sum())} revenue and
{money(df.profit_usd.sum())} profit after all costs including cancellation
preparation costs. Cancelled cases consumed ${sunk:,.0f} of sunk preparation
cost. Reducing the cancellation rate by 2 percentage points (about
{int(0.02*sched):,} cases) would recover roughly
{money(0.02*sched*comp.revenue_usd.mean())} in revenue at average case value,
before rescheduling effects — the business case for pre-assessment and bed
management investment.

## Recommendations (prioritized)

1. **Pre-assessment and confirmation (highest impact):** nurse-led screening
   7-14 days before elective surgery, 48-hour confirmation, explicit fasting
   instructions; target patient-related cancellations and same-day detection.
2. **Protect elective capacity:** ring-fence beds/theatre sessions for elective
   lists, especially Monday and winter; forecast ICU/ward beds 72 hours ahead.
3. **Monday list redesign:** fewer high-risk elective cases on Mondays, earlier
   list validation, standby/backfill patient pool for short-notice slots.
4. **Department focus:** Ophthalmology and ENT list management (overbooking
   with standby patients); Gynecology/Neurosurgery start-delay review.
5. **Realistic scheduling:** re-plan procedures/surgeons with duration ratio
   persistently above 1.05x; publish planned-vs-actual feedback monthly.
6. **Rostering reliability:** surgeon/anesthesiologist unavailability and admin
   errors together cause about one in seven cancellations; tighten leave
   cover and list validation 7 days ahead.
7. **Monitor with this dashboard:** weekly cancellation rate by department,
   reason and timing; review staff metrics quarterly with case-mix context.

## Limitations

Synthetic data with plausible patterns, not measured hospital performance.
No waiting-list, referral, staffing-cost, theatre-session or patient-reported
data. Financial figures are simplified (no payer mix or fixed-cost allocation).
Staff comparisons are unadjusted for case-mix. The forecast-free design is
deliberate: this project explains one year of operations and where to intervene.
"""
    (ROOT / "reports").mkdir(exist_ok=True)
    md_path = ROOT / "reports/hospital_operations_report.md"
    md_path.write_text(report)
    build_pdf(report, ROOT / "reports/hospital_operations_report.pdf")
    print(f"Scheduled {sched:,} | Completed {comp_n:,} | Cancelled {canc_n:,} "
          f"({pct(rate)}) | Top reason: {top_reason.cancellation_reason}")
    print("Wrote", md_path)


def build_pdf(markdown: str, out: Path):
    """Render the Markdown report to PDF with ReportLab (headings, text,
    bullets, tables, embedded figures)."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("body2", parent=styles["BodyText"], fontSize=10.5, leading=15)
    h1 = ParagraphStyle("h1x", parent=styles["Title"], fontSize=20, leading=24,
                        textColor=colors.HexColor("#14406B"))
    h2 = ParagraphStyle("h2x", parent=styles["Heading2"], fontSize=14,
                        textColor=colors.HexColor("#14406B"), spaceBefore=14)
    h3 = ParagraphStyle("h3x", parent=styles["Heading3"], fontSize=12,
                        textColor=colors.HexColor("#14406B"))
    cell = ParagraphStyle("cell", parent=body, fontSize=7.5, leading=9.5)
    head = ParagraphStyle("head", parent=cell, textColor=colors.white,
                          fontName="Helvetica-Bold")

    def inline(s):
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        import re
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"`([^`]+)`", r"\1", s)
        return s

    story, lines, i = [], markdown.splitlines(), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            data = [[Paragraph(inline(c), head if r == 0 else cell)
                     for c in row] for r, row in enumerate(rows)]
            t = Table(data, repeatRows=1, hAlign="LEFT")
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14406B")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D5E0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F4F7FA")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            story += [t, Spacer(1, 6)]
            continue
        if line.startswith("!["):
            img = ROOT / "reports" / line.split("](")[1].rstrip(")")
            if img.exists():
                story += [Image(str(img), width=165*mm, height=88*mm,
                                kind="proportional"), Spacer(1, 6)]
        elif line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), h1))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), h2))
        elif line.startswith("### "):
            story.append(Paragraph(inline(line[4:]), h3))
        elif line.startswith("> "):
            story.append(Paragraph(inline(line[2:]), body))
        elif line.startswith("- "):
            story.append(Paragraph("• " + inline(line[2:]), body))
        elif line.strip():
            # join wrapped paragraph lines
            para = [line]
            while i + 1 < len(lines) and lines[i+1].strip() and \
                    not lines[i+1].startswith(("#", "-", "|", ">", "!")):
                i += 1; para.append(lines[i].strip())
            story.append(Paragraph(inline(" ".join(para)), body))
            story.append(Spacer(1, 4))
        i += 1

    def footer(canvas, doc):
        canvas.saveState(); canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#5B6B7B"))
        canvas.drawString(15*mm, 12*mm,
                          "Hospital Operations Analytics — synthetic data, fictional hospital")
        canvas.drawRightString(195*mm, 12*mm, f"Page {doc.page}")
        canvas.restoreState()

    SimpleDocTemplate(str(out), pagesize=A4, topMargin=16*mm, bottomMargin=16*mm,
                      leftMargin=15*mm, rightMargin=15*mm,
                      title="Hospital Operations Analytics Report",
                      author="Mahmoud").build(story, onFirstPage=footer, onLaterPages=footer)
    print("Wrote", out, f"({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
