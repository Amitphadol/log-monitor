# Log Monitor

A Python-based log monitoring tool built as DevOps practice.

## What it does
- Downloads real Linux system logs from Loghub
- Parses and classifies log lines into ERROR / WARN / INFO
- Stores incidents in a SQLite3 database
- Queries incidents by severity, source, and keyword
- Includes a Unix shell script for quick log grepping

## Stack
- Python 3
- SQLite3
- Bash / Unix shell

## Files

- **monitor.py**: Downloads logs from Loghub, parses and classifies log lines, and stores incidents in a SQLite3 database.
- **query.py**: Queries the database and displays results.
- **customize_monitor.py**: A Python script for customizing log monitoring.
- **parse_logs.sh**: A Unix shell script for quick log grepping.

## How to run
The tool can be run in two modes: local log file mode and system log mode. In local log file mode, the tool will parse the log file passed as an argument. In system log mode, the tool will download the latest system logs from Loghub and parse them.

To run the tool in local log file mode, set the LOG_TYPE_SYSTEM variable to True in the **monitor.py** script:

## Author
- Amit Pramod Phad - Practice - Done
