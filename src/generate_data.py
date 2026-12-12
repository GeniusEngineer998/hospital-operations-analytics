"""Generate realistic SYNTHETIC surgery-level data for a fictional hospital.

One full year (2025), 8 departments, 10 operating rooms, fictional surgeons,
anesthesiologists and nursing teams. Patterns baked in: seasonality (winter
illness cancellations, summer elective peak), weekday effects (Monday backlog,
quiet Sundays), department/staff variation, urgency mix and cancellation
drivers. Fixed seed -> fully reproducible. No real patients or staff.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(7)

# department: (monthly weight, base cancellation prob, complication prob,
#              procedures[(name, planned minutes, base LOS days, revenue USD)])
DEPARTMENTS = {
    "General Surgery": (0.20, 0.10, 0.045, [
        ("Laparoscopic cholecystectomy", 75, 1.5, 4200), ("Hernia repair", 70, 1.2, 3600),
        ("Appendectomy", 60, 2.0, 3400), ("Colectomy", 180, 6.0, 11500),
        ("Thyroidectomy", 110, 2.0, 6800)]),
    "Orthopedic Surgery": (0.19, 0.09, 0.038, [
        ("Total knee replacement", 120, 3.5, 14200), ("Total hip replacement", 115, 3.8, 14800),
        ("ACL reconstruction", 90, 1.0, 7900), ("Fracture fixation", 95, 3.0, 8600),
        ("Spinal decompression", 150, 4.0, 12900)]),
    "Cardiac Surgery": (0.08, 0.07, 0.085, [
        ("Coronary artery bypass graft", 240, 7.0, 28600), ("Valve replacement", 230, 7.5, 29800),
        ("Pacemaker implantation", 70, 2.0, 9800)]),
    "Neurosurgery": (0.07, 0.08, 0.078, [
        ("Craniotomy", 210, 6.5, 22400), ("Laminectomy", 140, 4.0, 13600),
        ("VP shunt insertion", 80, 3.0, 9200)]),
    "Gynecology": (0.14, 0.11, 0.032, [
        ("Cesarean section", 55, 3.0, 3900), ("Hysterectomy", 130, 3.5, 8200),
        ("Ovarian cystectomy", 85, 2.0, 5600), ("Myomectomy", 115, 3.0, 7400)]),
    "Urology": (0.11, 0.10, 0.036, [
        ("Prostatectomy", 150, 4.0, 11800), ("Kidney stone lithotripsy", 50, 0.8, 4300),
        ("Nephrectomy", 170, 5.0, 13900), ("TURP", 75, 2.5, 6100)]),
    "ENT Surgery": (0.10, 0.12, 0.022, [
        ("Tonsillectomy", 45, 0.7, 2800), ("Septoplasty", 70, 1.0, 3900),
        ("Sinus surgery (FESS)", 90, 1.2, 5400), ("Thyroid lobectomy", 105, 2.0, 6600)]),
    "Ophthalmology": (0.11, 0.13, 0.015, [
        ("Cataract surgery", 35, 0.3, 2600), ("Vitrectomy", 80, 1.0, 5900),
        ("Glaucoma surgery", 60, 0.8, 4700)]),
}

FIRST = ["Adam", "Layla", "Omar", "Nour", "Bilal", "Sara", "Youssef", "Mona",
         "Tarek", "Hana", "Samir", "Dina", "Rami", "Aya", "Fady", "Rana",
         "Hossam", "Nadia", "Sherif", "Maha", "Adel", "Iman", "Wael", "Salma",
         "Amr", "Heba", "Khaled", "Rania", "Mostafa", "Dalia", "Ahmed", "Lina"]
LAST = ["Nasser", "Haddad", "Aziz", "Farouk", "Saleh", "Mansour", "Khalil", "Rizk",
        "Habib", "Sabbagh", "Naguib", "Fahmy", "Osman", "Barakat", "Hanna", "Soliman",
        "Gaber", "Tawfik", "Rashad", "Selim", "Fouad", "Helmy", "Zaki", "Lotfy",
        "Shoukry", "Wahba", "Ezzat", "Nassar", "Bakr", "Saber", "Ghanem", "Rady"]

CANCEL_REASONS = [
    ("Patient illness / infection", 0.24), ("No ICU or ward bed available", 0.16),
    ("Emergency case took priority", 0.14), ("Patient not fasting / pre-op instructions", 0.10),
    ("Patient declined / no-show", 0.09), ("Surgeon unavailable", 0.07),
    ("Anesthesiologist unavailable", 0.06), ("Equipment issue", 0.05),
    ("Administrative / scheduling error", 0.05), ("Blood products unavailable", 0.04),
]
MONTH_FACTOR = [0.94, 0.93, 1.02, 1.03, 1.05, 1.08, 1.10, 1.06, 1.04, 1.03, 0.99, 0.92]
WINTER_ILLNESS = {1: 1.55, 2: 1.45, 12: 1.40, 11: 1.15}


def make_staff():
    surgeons, i = [], 0
    for dept in DEPARTMENTS:
        for _ in range(4):
            surgeons.append({
                "surgeon_id": f"SUR-{i+1:02d}", "surgeon": f"Dr. {FIRST[i]} {LAST[i]}",
                "department": dept,
                "cancel_factor": float(RNG.normal(1.0, 0.22)),
                "speed_factor": float(RNG.normal(1.0, 0.09)),
                "delay_factor": float(RNG.normal(1.0, 0.30)),
                "complication_factor": float(RNG.normal(1.0, 0.25)),
            }); i += 1
    anesth = [{"anesthesiologist_id": f"ANE-{j+1:02d}",
               "anesthesiologist": f"Dr. {FIRST[(j*2+3) % 32]} {LAST[(j*3+7) % 32]}",
               "cancel_factor": float(RNG.normal(1.0, 0.18)),
               "delay_factor": float(RNG.normal(1.0, 0.28))} for j in range(14)]
    nursing = [{"nursing_team_id": f"NUR-{chr(65+j)}", "nursing_team": f"Nursing Team {chr(65+j)}",
                "delay_factor": float(RNG.normal(1.0, 0.25)),
                "complication_factor": float(RNG.normal(1.0, 0.18))} for j in range(10)]
    return surgeons, anesth, nursing


def build() -> pd.DataFrame:
    surgeons, anesth, nursing = make_staff()
    by_dept = {d: [s for s in surgeons if s["department"] == d] for d in DEPARTMENTS}
    dept_names = list(DEPARTMENTS)
    dept_weights = np.array([DEPARTMENTS[d][0] for d in dept_names]); dept_weights /= dept_weights.sum()
    rows, case_no = [], 0
    for date in pd.date_range("2025-01-01", "2025-12-31"):
        wd = date.weekday()  # Mon=0
        base = {0: 66, 1: 64, 2: 63, 3: 60, 4: 52, 5: 26, 6: 14}[wd]
        n = int(round(base * MONTH_FACTOR[date.month - 1] * RNG.normal(1.0, 0.07)))
        for _ in range(n):
            case_no += 1
            dept = str(RNG.choice(dept_names, p=dept_weights))
            _, base_cancel, base_comp, procedures = DEPARTMENTS[dept]
            proc, planned, base_los, base_rev = procedures[RNG.integers(len(procedures))]
            weekend = wd >= 5
            urgency = RNG.choice(["Elective", "Urgent", "Emergency"],
                                 p=[0.18, 0.34, 0.48] if weekend else [0.72, 0.19, 0.09])
            surgeon = by_dept[dept][RNG.integers(4)]
            ane = anesth[RNG.integers(len(anesth))]
            nur = nursing[RNG.integers(len(nursing))]
            age_band = RNG.choice(["0-17", "18-39", "40-59", "60-74", "75+"],
                                  p=[0.08, 0.27, 0.33, 0.22, 0.10])
            asa = int(RNG.choice([1, 2, 3, 4], p=[0.28, 0.42, 0.23, 0.07]))
            complexity = RNG.choice(["Low", "Medium", "High"], p=[0.38, 0.42, 0.20])
            planned_min = int(round(planned * {"Low": 0.85, "Medium": 1.0, "High": 1.3}[complexity]
                                    * RNG.normal(1.0, 0.08)))
            hour = int(RNG.choice(range(7, 18), p=np.array(
                [16, 18, 15, 12, 10, 8, 7, 6, 4, 2.5, 1.5]) / 100)) if urgency == "Elective" \
                else int(RNG.integers(0, 24))
            start = date + pd.Timedelta(hours=hour, minutes=int(RNG.choice([0, 15, 30, 45])))

            # Cancellation probability: department, urgency, weekday, season, staff, patient
            p = base_cancel * surgeon["cancel_factor"] * (0.6 + 0.4 * ane["cancel_factor"])
            p *= {"Elective": 1.25, "Urgent": 0.45, "Emergency": 0.10}[urgency]
            if wd == 0: p *= 1.28                      # Monday backlog
            if date.month in WINTER_ILLNESS: p *= 1.18  # winter illness / bed pressure
            if age_band in ("60-74", "75+"): p *= 1.15
            if asa >= 3: p *= 1.12
            cancelled = RNG.random() < min(p, 0.45)

            row = {
                "case_id": f"CASE-{case_no:05d}", "scheduled_datetime": start,
                "date": date, "year": 2025, "month": date.month,
                "year_month": f"2025-{date.month:02d}", "weekday": date.day_name(),
                "department": dept, "procedure": proc, "urgency": urgency,
                "operating_room": f"OR-{RNG.integers(1, 11):02d}",
                "surgeon_id": surgeon["surgeon_id"], "surgeon": surgeon["surgeon"],
                "anesthesiologist_id": ane["anesthesiologist_id"],
                "anesthesiologist": ane["anesthesiologist"],
                "nursing_team_id": nur["nursing_team_id"], "nursing_team": nur["nursing_team"],
                "patient_age_band": age_band,
                "patient_gender": RNG.choice(["Female", "Male"], p=[0.52, 0.48]),
                "asa_score": asa, "complexity": complexity,
                "planned_duration_min": planned_min,
                "status": "Cancelled" if cancelled else "Completed",
            }
            if cancelled:
                reasons = [r for r, _ in CANCEL_REASONS]
                weights = np.array([w for _, w in CANCEL_REASONS], dtype=float)
                if date.month in WINTER_ILLNESS:
                    weights[0] *= WINTER_ILLNESS[date.month]; weights[1] *= 1.25
                if urgency != "Elective":
                    weights[2] *= 0.3
                weights /= weights.sum()
                row.update({
                    "cancellation_reason": str(RNG.choice(reasons, p=weights)),
                    "cancellation_timing": str(RNG.choice(
                        ["More than 7 days before", "2-7 days before", "1 day before",
                         "Same day, before OR", "In operating room"],
                        p=[0.16, 0.24, 0.22, 0.31, 0.07])),
                    "actual_duration_min": np.nan, "start_delay_min": np.nan,
                    "complication": np.nan, "length_of_stay_days": np.nan,
                    "readmission_30d": np.nan,
                    "revenue_usd": 0.0,
                    "cost_usd": round(float(RNG.uniform(180, 950)), 2),  # sunk preparation cost
                })
            else:
                delay = max(0.0, RNG.lognormal(2.6, 0.75) * surgeon["delay_factor"]
                            * ane["delay_factor"] * nur["delay_factor"]
                            * (1.25 if wd == 0 else 1.0))
                actual = planned_min * surgeon["speed_factor"] * RNG.normal(1.0, 0.13)
                comp_p = base_comp * surgeon["complication_factor"] * nur["complication_factor"]
                comp_p *= {"Elective": 0.8, "Urgent": 1.25, "Emergency": 1.8}[urgency]
                comp_p *= {1: 0.6, 2: 0.9, 3: 1.4, 4: 2.0}[asa]
                complication = bool(RNG.random() < min(comp_p, 0.4))
                los = max(0.2, base_los * RNG.normal(1.0, 0.35)
                          * (1.9 if complication else 1.0) * (1.25 if asa >= 3 else 1.0))
                readmit_p = 0.028 * (2.4 if complication else 1.0) * (1.5 if asa >= 3 else 1.0)
                revenue = base_rev * RNG.normal(1.0, 0.10) * (1.18 if urgency == "Emergency" else 1.0)
                cost = revenue * RNG.normal(0.68, 0.09) + actual * 6.5
                row.update({
                    "cancellation_reason": "", "cancellation_timing": "",
                    "actual_duration_min": round(float(actual), 1),
                    "start_delay_min": round(float(delay), 1),
                    "complication": complication,
                    "length_of_stay_days": round(float(los), 1),
                    "readmission_30d": bool(RNG.random() < readmit_p),
                    "revenue_usd": round(float(revenue), 2),
                    "cost_usd": round(float(cost), 2),
                })
            row["profit_usd"] = round(row["revenue_usd"] - row["cost_usd"], 2)
            rows.append(row)
    df = pd.DataFrame(rows).sort_values("scheduled_datetime").reset_index(drop=True)
    return df


def _agg(df, keys):
    g = df.groupby(keys, as_index=False).agg(
        scheduled=("case_id", "count"),
        completed=("status", lambda s: (s == "Completed").sum()),
        cancelled=("status", lambda s: (s == "Cancelled").sum()),
        avg_planned_duration_min=("planned_duration_min", "mean"),
        revenue_usd=("revenue_usd", "sum"), cost_usd=("cost_usd", "sum"),
        profit_usd=("profit_usd", "sum"))
    comp = df[df.status == "Completed"]
    extra = comp.groupby(keys, as_index=False).agg(
        avg_actual_duration_min=("actual_duration_min", "mean"),
        avg_start_delay_min=("start_delay_min", "mean"),
        complication_rate=("complication", "mean"),
        avg_length_of_stay_days=("length_of_stay_days", "mean"),
        readmission_rate=("readmission_30d", "mean"))
    out = g.merge(extra, on=keys, how="left")
    out["cancellation_rate"] = out.cancelled / out.scheduled
    out["completion_rate"] = out.completed / out.scheduled
    out["duration_ratio"] = out.avg_actual_duration_min / out.avg_planned_duration_min
    return out.round(4)


def summarise(df):
    monthly = _agg(df, ["year_month", "month"])
    monthly["cancellation_rate_mom_change"] = monthly.cancellation_rate.diff().round(4)
    dept = _agg(df, ["department"]).sort_values("cancellation_rate", ascending=False)
    reasons = (df[df.status == "Cancelled"].groupby("cancellation_reason", as_index=False)
               .agg(cancelled_cases=("case_id", "count"),
                    sunk_cost_usd=("cost_usd", "sum")))
    reasons["share_of_cancellations"] = (reasons.cancelled_cases / reasons.cancelled_cases.sum()).round(4)
    reasons = reasons.sort_values("cancelled_cases", ascending=False)
    timing = (df[df.status == "Cancelled"].groupby("cancellation_timing", as_index=False)
              .agg(cancelled_cases=("case_id", "count")))
    timing["share_of_cancellations"] = (timing.cancelled_cases / timing.cancelled_cases.sum()).round(4)
    surgeons = _agg(df, ["surgeon_id", "surgeon", "department"]).sort_values("scheduled", ascending=False)
    anesth = _agg(df, ["anesthesiologist_id", "anesthesiologist"]).sort_values("scheduled", ascending=False)
    nursing = _agg(df, ["nursing_team_id", "nursing_team"]).sort_values("scheduled", ascending=False)
    urgency = _agg(df, ["urgency"])
    weekday = _agg(df, ["weekday"])
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday["s"] = weekday.weekday.map({d: i for i, d in enumerate(order)})
    weekday = weekday.sort_values("s").drop(columns="s")
    # OR utilization: (actual duration + 30 min turnover) / (operating days x 12 h)
    comp = df[df.status == "Completed"].copy()
    comp["occupied_min"] = comp.actual_duration_min + 30
    oru = comp.groupby(["operating_room", "year_month"], as_index=False).agg(
        completed_cases=("case_id", "count"), occupied_minutes=("occupied_min", "sum"))
    days = df.groupby("year_month")["date"].nunique().rename("operating_days")
    oru = oru.join(days, on="year_month")
    oru["available_minutes"] = oru.operating_days * 12 * 60
    oru["utilization_rate"] = (oru.occupied_minutes / oru.available_minutes).round(4)
    return {"monthly_summary": monthly, "department_summary": dept,
            "cancellation_reasons": reasons, "cancellation_timing": timing,
            "staff_surgeons": surgeons, "staff_anesthesiologists": anesth,
            "staff_nursing_teams": nursing, "urgency_summary": urgency,
            "weekday_summary": weekday, "or_utilization": oru}


def main():
    df = build()
    (ROOT / "data/raw").mkdir(parents=True, exist_ok=True)
    (ROOT / "data/processed").mkdir(parents=True, exist_ok=True)
    df.to_csv(ROOT / "data/raw/surgeries.csv", index=False)
    for name, frame in summarise(df).items():
        frame.to_csv(ROOT / f"data/processed/{name}.csv", index=False)
    done = (df.status == "Completed").sum(); canc = (df.status == "Cancelled").sum()
    print(f"Scheduled {len(df):,} | Completed {done:,} | Cancelled {canc:,} "
          f"| Cancellation rate {canc/len(df):.1%}")


if __name__ == "__main__":
    main()
