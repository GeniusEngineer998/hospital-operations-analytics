"""Build report figures (PNG) from processed CSV files."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports/figures"
NAVY, TEAL, AMBER, RED = "#14406B", "#1B998B", "#F2A541", "#D64545"
plt.rcParams.update({"figure.dpi": 160, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})


def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig); print("Wrote", FIG / name)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    P = ROOT / "data/processed"
    monthly = pd.read_csv(P / "monthly_summary.csv")
    dept = pd.read_csv(P / "department_summary.csv")
    reasons = pd.read_csv(P / "cancellation_reasons.csv")
    timing = pd.read_csv(P / "cancellation_timing.csv")
    surgeons = pd.read_csv(P / "staff_surgeons.csv")
    oru = pd.read_csv(P / "or_utilization.csv")
    weekday = pd.read_csv(P / "weekday_summary.csv")

    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(monthly.year_month, monthly.completed, color=TEAL, label="Completed")
    ax.bar(monthly.year_month, monthly.cancelled, bottom=monthly.completed,
           color=RED, label="Cancelled")
    ax2 = ax.twinx()
    ax2.plot(monthly.year_month, monthly.cancellation_rate * 100, color=NAVY,
             marker="o", lw=2.2, label="Cancellation rate (%)")
    ax2.set_ylabel("Cancellation rate (%)"); ax.set_ylabel("Surgeries")
    ax.set_title("Completed vs cancelled surgeries by month (2025)")
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left")
    save(fig, "01_monthly_completed_cancelled.png")

    d = dept.sort_values("cancellation_rate")
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    ax.barh(d.department, d.cancellation_rate * 100, color=NAVY)
    ax.axvline(10.4, color=RED, ls="--", label="Hospital average")
    for i, v in enumerate(d.cancellation_rate * 100):
        ax.text(v + 0.2, i, f"{v:.1f}%", va="center")
    ax.set_xlabel("Cancellation rate (%)"); ax.set_title("Cancellation rate by department")
    ax.legend(frameon=False)
    save(fig, "02_cancellation_by_department.png")

    r = reasons.sort_values("cancelled_cases")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.barh(r.cancellation_reason, r.cancelled_cases, color=AMBER)
    for i, (v, s) in enumerate(zip(r.cancelled_cases, r.share_of_cancellations)):
        ax.text(v + 8, i, f"{v} ({s:.0%})", va="center", fontsize=9)
    ax.set_xlabel("Cancelled cases"); ax.set_title("Cancellation reasons (2025)")
    save(fig, "03_cancellation_reasons.png")

    order = ["More than 7 days before", "2-7 days before", "1 day before",
             "Same day, before OR", "In operating room"]
    t = timing.set_index("cancellation_timing").reindex(order)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar([o.replace(", ", ",\n") for o in order], t.cancelled_cases, color=RED, alpha=0.85)
    ax.set_ylabel("Cancelled cases"); ax.set_title("When cancellations happen")
    ax.tick_params(axis="x", labelsize=8.5)
    save(fig, "04_cancellation_timing.png")

    s = surgeons.sort_values("cancellation_rate")
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = [TEAL if v < 0.09 else RED if v > 0.12 else NAVY for v in s.cancellation_rate]
    ax.barh(s.surgeon + " (" + s.department.str.replace(" Surgery", "") + ")",
             s.cancellation_rate * 100, color=colors)
    ax.set_xlabel("Cancellation rate (%)")
    ax.set_title("Surgeon cancellation rate (case-mix differs by department)")
    ax.tick_params(axis="y", labelsize=7.5)
    save(fig, "05_surgeon_cancellation_rate.png")

    avg_or = oru.groupby("operating_room").utilization_rate.mean() * 100
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(avg_or.index, avg_or.values, color=TEAL)
    ax.set_ylim(0, 100); ax.set_ylabel("Utilization (%)")
    ax.set_title("Average operating-room utilization (12-hour operating day)")
    save(fig, "06_or_utilization.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(weekday.weekday, weekday.cancellation_rate * 100, color=NAVY)
    ax.set_ylabel("Cancellation rate (%)")
    ax.set_title("Cancellation rate by weekday (Monday backlog effect)")
    ax.tick_params(axis="x", rotation=30, labelsize=9)
    save(fig, "07_cancellation_by_weekday.png")


if __name__ == "__main__":
    main()
