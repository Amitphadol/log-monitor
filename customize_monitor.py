import sqlite3
import re
import os

DB_FILE = "db/incidents.db"

#  DISPLAY HELPERS
def print_header():
    print("\n" + "=" * 60)
    print("         LOG MONITOR — CUSTOM SEARCH TOOL")
    print("=" * 60)

def print_divider():
    print("-" * 60)

def print_results(rows, columns):
    if not rows:
        print("\n   No results found for your search.\n")
        return
    print(f"\n  {len(rows)} result(s) found:\n")
    print_divider()
    for row in rows:
        for col, val in zip(columns, row):
            print(f"  {col:<12}: {val}")
        print_divider()

#  MENU

def show_menu():
    print("\nWhat would you like to search by?\n")
    print("  [1] Log Level     (ERROR / WARN / INFO)")
    print("  [2] Keyword       (search inside message)")
    print("  [3] Source        (which service/process)")
    print("  [4] Date          (e.g. Jun 14)")
    print("  [5] Time Range    (e.g. 10:00 to 12:00)")
    print("  [6] Combined      (level + keyword together)")
    print("  [7] Summary       (count by level)")
    print("  [0] Exit\n")
    return input("  Enter your choice: ").strip()

#  SEARCH FUNCTIONS

def search_by_level(conn):
    print("\nAvailable levels: ERROR | WARN | INFO")
    level = input("  Enter level: ").strip().upper()
    limit = input("  Max results to show (default 20): ").strip()
    limit = int(limit) if limit.isdigit() else 20

    rows = conn.execute(
        """SELECT timestamp, level, source, message
           FROM incidents
           WHERE level = ?
           ORDER BY id DESC
           LIMIT ?""",
        (level, limit)
    ).fetchall()

    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def search_by_keyword(conn):
    keyword = input("\n  Enter keyword to search in message: ").strip()
    limit = input("  Max results to show (default 20): ").strip()
    limit = int(limit) if limit.isdigit() else 20

    rows = conn.execute(
        """SELECT timestamp, level, source, message
           FROM incidents
           WHERE message LIKE ?
           ORDER BY id DESC
           LIMIT ?""",
        (f"%{keyword}%", limit)
    ).fetchall()

    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def search_by_source(conn):
    # Show available sources first
    sources = conn.execute(
        "SELECT DISTINCT source FROM incidents ORDER BY source"
    ).fetchall()

    print("\n  Available sources:")
    for s in sources[:20]:  # show first 20
        print(f"    - {s[0]}")

    source = input("\n  Enter source name (or part of it): ").strip()
    limit = input("  Max results to show (default 20): ").strip()
    limit = int(limit) if limit.isdigit() else 20

    rows = conn.execute(
        """SELECT timestamp, level, source, message
           FROM incidents
           WHERE source LIKE ?
           ORDER BY id DESC
           LIMIT ?""",
        (f"%{source}%", limit)
    ).fetchall()

    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def search_by_date(conn):
    print("\n  Date format examples: 'Jun 14'  'Jun  1'  'Dec 31'")
    date = input("  Enter date: ").strip()
    limit = input("  Max results to show (default 20): ").strip()
    limit = int(limit) if limit.isdigit() else 20

    rows = conn.execute(
        """SELECT timestamp, level, source, message
           FROM incidents
           WHERE timestamp LIKE ?
           ORDER BY id DESC
           LIMIT ?""",
        (f"%{date}%", limit)
    ).fetchall()

    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def search_by_time_range(conn):
    print("\n  Time format: HH:MM  (24hr, e.g. 09:00 or 14:30)")
    start = input("  Start time: ").strip()
    end   = input("  End time:   ").strip()
    limit = input("  Max results to show (default 20): ").strip()
    limit = int(limit) if limit.isdigit() else 20

    # timestamp format in loghub: "Jun 14 15:16:01"
    # we extract HH:MM using SUBSTR on the time portion
    rows = conn.execute(
        """SELECT timestamp, level, source, message
           FROM incidents
           WHERE SUBSTR(timestamp, -8, 5) BETWEEN ? AND ?
           ORDER BY timestamp ASC
           LIMIT ?""",
        (start, end, limit)
    ).fetchall()

    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def search_combined(conn):
    print("\n  Combined search: Level + Keyword\n")
    print("  Available levels: ERROR | WARN | INFO (leave blank to skip)")
    level   = input("  Level: ").strip().upper()
    keyword = input("  Keyword in message (leave blank to skip): ").strip()
    limit   = input("  Max results to show (default 20): ").strip()
    limit   = int(limit) if limit.isdigit() else 20

    query  = "SELECT timestamp, level, source, message FROM incidents WHERE 1=1"
    params = []

    if level:
        query += " AND level = ?"
        params.append(level)
    if keyword:
        query += " AND message LIKE ?"
        params.append(f"%{keyword}%")

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, params).fetchall()
    print_results(rows, ["Timestamp", "Level", "Source", "Message"])


def show_summary(conn):
    print("\n")
    print_divider()
    print("  INCIDENT SUMMARY")
    print_divider()

    # Count by level
    rows = conn.execute(
        "SELECT level, COUNT(*) FROM incidents GROUP BY level ORDER BY COUNT(*) DESC"
    ).fetchall()
    print("\n  By Level:")
    for level, count in rows:
        bar = "||" * min(count // 5, 40)
        print(f"    {level:<8} {count:>5}  {bar}")

    # Top 5 sources
    rows = conn.execute(
        """SELECT source, COUNT(*) as total FROM incidents
           GROUP BY source ORDER BY total DESC LIMIT 5"""
    ).fetchall()
    print("\n  Top 5 Sources:")
    for source, count in rows:
        print(f"    {source:<30} {count} incidents")

    # Total
    total = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
    print(f"\n  Total incidents in DB: {total}")
    print_divider()

#  MAIN LOOP

def main():
    if not os.path.exists(DB_FILE):
        print(f"\n Database not found at {DB_FILE}")
        print("   Please run monitor.py first to load logs.\n")
        return

    conn = sqlite3.connect(DB_FILE)
    print_header()

    while True:
        choice = show_menu()

        if choice == "1":
            search_by_level(conn)
        elif choice == "2":
            search_by_keyword(conn)
        elif choice == "3":
            search_by_source(conn)
        elif choice == "4":
            search_by_date(conn)
        elif choice == "5":
            search_by_time_range(conn)
        elif choice == "6":
            search_combined(conn)
        elif choice == "7":
            show_summary(conn)
        elif choice == "0":
            print("\n   Exiting Log Monitor. Goodbye!\n")
            break
        else:
            print("\n    Invalid choice, please try again.")

    conn.close()

if __name__ == "__main__":
    main()