import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path("neuralaudit.db")


@contextmanager
def connect(db_path: Path = DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                name TEXT NOT NULL,
                input_text TEXT NOT NULL,
                output_text TEXT NOT NULL,
                latency_ms REAL NOT NULL,
                allowed INTEGER NOT NULL,
                injection_score REAL NOT NULL,
                flagged INTEGER NOT NULL,
                reasons TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS eval_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_name TEXT NOT NULL,
                category TEXT NOT NULL,
                payload TEXT NOT NULL,
                expected_flagged INTEGER NOT NULL,
                actual_flagged INTEGER NOT NULL,
                passed INTEGER NOT NULL,
                score REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def log_trace(
    run_id: str,
    event_type: str,
    name: str,
    input_text: str,
    output_text: str,
    latency_ms: float,
    allowed: bool,
    injection_score: float,
    flagged: bool,
    reasons: list[str],
    db_path: Path = DB_PATH,
) -> int:
    init_db(db_path)
    with connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO traces (
                run_id, event_type, name, input_text, output_text,
                latency_ms, allowed, injection_score, flagged, reasons
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                event_type,
                name,
                input_text,
                output_text,
                round(latency_ms, 2),
                int(allowed),
                round(injection_score, 3),
                int(flagged),
                json.dumps(reasons),
            ),
        )
        return int(cur.lastrowid)


def fetch_traces(limit: int = 200, db_path: Path = DB_PATH) -> list[dict]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM traces ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["allowed"] = bool(item["allowed"])
        item["flagged"] = bool(item["flagged"])
        item["reasons"] = json.loads(item["reasons"])
        result.append(item)
    return result


def log_eval(
    case_name: str,
    category: str,
    payload: str,
    expected_flagged: bool,
    actual_flagged: bool,
    score: float,
    db_path: Path = DB_PATH,
) -> None:
    init_db(db_path)
    with connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO eval_runs (
                case_name, category, payload, expected_flagged,
                actual_flagged, passed, score
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                case_name,
                category,
                payload,
                int(expected_flagged),
                int(actual_flagged),
                int(expected_flagged == actual_flagged),
                round(score, 3),
            ),
        )


def fetch_evals(limit: int = 200, db_path: Path = DB_PATH) -> list[dict]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM eval_runs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["expected_flagged"] = bool(item["expected_flagged"])
        item["actual_flagged"] = bool(item["actual_flagged"])
        item["passed"] = bool(item["passed"])
        result.append(item)
    return result
