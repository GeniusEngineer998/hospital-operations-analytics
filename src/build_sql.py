"""Build the SQLite database hospital.db from the synthetic dataset and
verify that every query in sql/queries.sql runs."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    df = pd.read_csv(ROOT / "data/raw/surgeries.csv")
    for col in ("complication", "readmission_30d"):
        df[col] = df[col].map({True: 1, False: 0, "True": 1, "False": 0})
    db_path = ROOT / "hospital.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.executescript((ROOT / "sql/schema.sql").read_text())
    df.to_sql("surgeries", con, if_exists="append", index=False)
    con.commit()

    queries = [q.strip() for q in (ROOT / "sql/queries.sql").read_text().split(";")
               if "SELECT" in q.upper()]
    for i, q in enumerate(queries, 1):
        rows = con.execute(q).fetchall()
        print(f"Query {i}: {len(rows)} rows, first row: {rows[0]}")
    total = con.execute("SELECT COUNT(*) FROM surgeries").fetchone()[0]
    con.close()
    print(f"Wrote {db_path} with {total:,} rows; {len(queries)} queries verified.")


if __name__ == "__main__":
    main()
