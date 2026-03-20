import sqlite3
import re
import os

LOG_TYPE_SYSTEM = False

if LOG_TYPE_SYSTEM:
    LOG_FILE = "/var/log/syslog"
else:
    LOG_FILE = "logs/system.log"

DB_FILE = "db/incidents.db"

# --- Setup DB ---
def setup_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            level TEXT,
            source TEXT,
            message TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    print("Database ready")

# --- Parse a log line ---
def parse_line(line):
    # Matches lines like: Jun 14 15:16:01 combo sshd: Failed password...
    pattern = r"^(\w+\s+\d+\s+[\d:]+)\s+(\S+)\s+(\S+):\s+(.+)$"
    match = re.match(pattern, line)
    if not match:
        return None

    timestamp, host, source, message = match.groups()

    # Classify severity
    msg_lower = message.lower()
    if any(w in msg_lower for w in ["error", "failed", "failure", "critical"]):
        level = "ERROR"
    elif any(w in msg_lower for w in ["warn", "warning"]):
        level = "WARN"
    else:
        level = "INFO"

    return (timestamp, level, source, message)

# --- Load logs into DB ---
def load_logs(conn):
    if not os.path.exists(LOG_FILE):
        print(f"Log file not found: {LOG_FILE}")
        return

    inserted = 0
    skipped = 0

    with open(LOG_FILE, "r") as f:
        for line in f:
            line = line.strip()
            parsed = parse_line(line)
            if parsed:
                conn.execute(
                    "INSERT INTO incidents (timestamp, level, source, message) VALUES (?, ?, ?, ?)",
                    parsed
                )
                inserted += 1
            else:
                skipped += 1

    conn.commit()
    print(f"Inserted {inserted} records | Skipped {skipped} unparseable lines")

# --- Main ---
if __name__ == "__main__":
    conn = sqlite3.connect(DB_FILE)
    setup_db(conn)
    load_logs(conn)
    conn.close()