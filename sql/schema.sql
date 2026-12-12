-- Hospital Operations Analytics — SQLite schema
-- Synthetic data for a fictional hospital (2025). No real patients or staff.
DROP TABLE IF EXISTS surgeries;
CREATE TABLE surgeries (
    case_id                 TEXT PRIMARY KEY,
    scheduled_datetime      TEXT NOT NULL,
    date                    TEXT NOT NULL,
    year                    INTEGER NOT NULL,
    month                   INTEGER NOT NULL,
    year_month              TEXT NOT NULL,
    weekday                 TEXT NOT NULL,
    department              TEXT NOT NULL,
    procedure               TEXT NOT NULL,
    urgency                 TEXT NOT NULL CHECK (urgency IN ('Elective','Urgent','Emergency')),
    operating_room          TEXT NOT NULL,
    surgeon_id              TEXT NOT NULL,
    surgeon                 TEXT NOT NULL,
    anesthesiologist_id     TEXT NOT NULL,
    anesthesiologist        TEXT NOT NULL,
    nursing_team_id         TEXT NOT NULL,
    nursing_team            TEXT NOT NULL,
    patient_age_band        TEXT NOT NULL,
    patient_gender          TEXT NOT NULL,
    asa_score               INTEGER NOT NULL,
    complexity              TEXT NOT NULL,
    planned_duration_min    INTEGER NOT NULL,
    status                  TEXT NOT NULL CHECK (status IN ('Completed','Cancelled')),
    cancellation_reason     TEXT,
    cancellation_timing     TEXT,
    actual_duration_min     REAL,
    start_delay_min         REAL,
    complication            INTEGER,  -- 1/0, NULL when cancelled
    length_of_stay_days     REAL,
    readmission_30d         INTEGER,  -- 1/0, NULL when cancelled
    revenue_usd             REAL NOT NULL,
    cost_usd                REAL NOT NULL,
    profit_usd              REAL NOT NULL
);
CREATE INDEX idx_surgeries_month      ON surgeries(year_month);
CREATE INDEX idx_surgeries_department ON surgeries(department);
CREATE INDEX idx_surgeries_status     ON surgeries(status);
CREATE INDEX idx_surgeries_surgeon    ON surgeries(surgeon_id);
CREATE INDEX idx_surgeries_or         ON surgeries(operating_room);
