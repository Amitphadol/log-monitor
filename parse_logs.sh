#!/bin/bash
# Grep log file and show only ERRORs and WARNings
LOG_FILE="logs/system.log"

echo "=== ERROR lines ==="
grep -i "error\|failed\|failure" "$LOG_FILE" | tail -20

echo ""
echo "=== WARN lines ==="
grep -i "warn" "$LOG_FILE" | tail -10

echo ""
echo "=== Total line count ==="
wc -l < "$LOG_FILE"