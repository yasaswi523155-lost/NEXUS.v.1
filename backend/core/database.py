import sqlite3
from pathlib import Path


class Database:
    """Small shared SQLite connection service for the backend foundation."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.connection = None

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(str(self.path), check_same_thread=False)
        statements = [
            """CREATE TABLE IF NOT EXISTS backend_health (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                initialized_at TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                firmware_version TEXT,
                connection_state TEXT NOT NULL,
                last_seen_at TEXT,
                updated_at TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                sequence_number INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                ultrasonic_cm REAL,
                accel_x REAL,
                accel_y REAL,
                accel_z REAL,
                gyro_x REAL,
                gyro_y REAL,
                gyro_z REAL,
                ldr_raw INTEGER,
                sensor_valid INTEGER NOT NULL,
                received_at TEXT NOT NULL,
                UNIQUE(device_id, sequence_number)
            )""",
            """CREATE TABLE IF NOT EXISTS risk_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                category TEXT NOT NULL,
                reasons TEXT NOT NULL,
                sensor_snapshot TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT,
                category TEXT NOT NULL,
                severity TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                acknowledged INTEGER NOT NULL DEFAULT 0,
                timestamp TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS historical_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                module TEXT NOT NULL,
                severity TEXT,
                timestamp TEXT NOT NULL,
                anonymous_metadata TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS operators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1
            )""",
            """CREATE TABLE IF NOT EXISTS system_configuration (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )""",
        ]
        for statement in statements:
            self.connection.execute(statement)
        self.connection.execute(
            """INSERT OR IGNORE INTO backend_health (id, initialized_at)
               VALUES (1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))"""
        )
        self.connection.commit()

    def check(self) -> bool:
        if self.connection is None:
            return False
        self.connection.execute("SELECT 1").fetchone()
        return True

    def close(self) -> None:
        if self.connection is not None:
            self.connection.close()
            self.connection = None
