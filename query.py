import sqlite3

DB_FILE = "db/incidents.db"

def run_query(conn, title, sql, params=()):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"{'='*50}")
    cursor = conn.execute(sql, params)
    rows = cursor.fetchall()
    if not rows:
        print("  No results found.")
    for row in rows:
        print(" ", row)

def main():
    conn = sqlite3.connect(DB_FILE)

    # 1. Count by severity level
    run_query(conn,
        "Incident Count by Severity",
        "SELECT level, COUNT(*) as total FROM incidents GROUP BY level ORDER BY total DESC"
    )

    # 2. Top 10 sources with most errors
    run_query(conn,
        "Top 10 Sources with Most ERRORs",
        """SELECT source, COUNT(*) as total FROM incidents
           WHERE level = 'ERROR'
           GROUP BY source ORDER BY total DESC LIMIT 10"""
    )

    # 3. Latest 10 incidents
    run_query(conn,
        "Latest 10 Incidents",
        "SELECT timestamp, level, source, message FROM incidents ORDER BY id DESC LIMIT 10"
    )

    # 4. Search for a keyword
    keyword = "password"
    run_query(conn,
        f"Incidents containing '{keyword}'",
        "SELECT timestamp, level, source, message FROM incidents WHERE message LIKE ?",
        (f"%{keyword}%",)
    )

    conn.close()

if __name__ == "__main__":
    main()