"""
Simple local lead storage using CSV.
Replace with PostgreSQL or Google Sheets API in production.
"""
import csv
import os
from datetime import datetime, timezone

LEADS_FILE = "leads.csv"


def save_lead(phone: str, industry: str, inquiry: str) -> None:
    file_exists = os.path.isfile(LEADS_FILE)
    with open(LEADS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp_utc", "phone", "industry", "inquiry"])
        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            phone,
            industry,
            inquiry,
        ])
