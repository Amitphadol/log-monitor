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

## How to run
```bash
python3 monitor.py   # parse and load logs
python3 query.py     # query and display results
./parse_logs.sh      # shell grep summary

