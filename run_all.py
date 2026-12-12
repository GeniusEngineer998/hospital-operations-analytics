"""Regenerate data, SQL database, charts, Excel, dashboard, Power BI package
and the English report (Markdown + PDF)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for script in ("generate_data.py", "build_sql.py", "build_charts.py",
               "build_excel.py", "build_dashboard.py", "build_powerbi.py",
               "analysis.py"):
    print(f"\n=== src/{script} ===")
    subprocess.run([sys.executable, str(ROOT / "src" / script)], check=True)
print("\nDone. Open dashboard/index.html, excel/hospital_operations_analysis.xlsx,")
print("reports/hospital_operations_report.pdf, or query hospital.db with sql/queries.sql")
