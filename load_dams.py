import re
import time
from io import StringIO

import pandas as pd
import requests

from db import get_connection

BASE_URL = "https://www.dws.gov.za/Hydrology/Weekly/DrainageWeek.aspx?region={}"
REGIONS = list("ABCDEFGHJKLMNPQRSTUVWX")
HEADERS = {"User-Agent": "Mozilla/5.0 (portfolio data project)"}


def to_num(series):
    """Remove the '#' marker and convert to numbers."""
    return pd.to_numeric(
        series.astype(str).str.replace("#", "", regex=False).str.strip(),
        errors="coerce",
    )


def clean(value):
    return None if pd.isna(value) else float(value)


def fetch_region(region):
    resp = requests.get(BASE_URL.format(region), headers=HEADERS, timeout=30)
    resp.raise_for_status()
    html = resp.text

    match = re.search(r"State of Dams on (\d{4}-\d{2}-\d{2})", html)
    if not match:
        return None, None
    report_date = match.group(1)

    df = None
    for table in pd.read_html(StringIO(html)):
        cols = [str(c).strip() for c in table.columns]
        if "Dam" in cols and "This Week" in cols:
            table.columns = cols
            df = table
            break
    if df is None:
        return None, None

    df = df[["Dam", "River", "FSC", "This Week", "Last Week", "Last Year"]].copy()
    df = df.dropna(subset=["Dam"])
    df["Dam"] = df["Dam"].astype(str).str.strip()
    df["River"] = df["River"].astype(str).str.strip()
    df = df[df["Dam"].str.lower() != "total"]

    dupes = df[df.duplicated("Dam", keep="first")]["Dam"].tolist()
    if dupes:
        print(f"  Region {region}: duplicate dam names kept once -> {dupes}")
    df = df.drop_duplicates("Dam", keep="first")

    df["FSC"] = to_num(df["FSC"])
    for col in ["This Week", "Last Week", "Last Year"]:
        df[col] = to_num(df[col])

    return report_date, df


conn = get_connection()
cur = conn.cursor()
total_rows = 0

for region in REGIONS:
    try:
        report_date, df = fetch_region(region)
        if df is None or df.empty:
            print(f"Region {region}: no data, skipped")
            continue

        for row in df.itertuples(index=False):
            cur.execute(
                """
                INSERT INTO dams (region, dam_name, river, fsc_million_m3)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (region, dam_name)
                DO UPDATE SET river = EXCLUDED.river,
                              fsc_million_m3 = EXCLUDED.fsc_million_m3
                RETURNING dam_id
                """,
                (region, row[0], row[1], clean(row[2])),
            )
            dam_id = cur.fetchone()[0]

            cur.execute(
                """
                INSERT INTO dam_levels
                    (dam_id, report_date, this_week_pct, last_week_pct, last_year_pct)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (dam_id, report_date)
                DO UPDATE SET this_week_pct = EXCLUDED.this_week_pct,
                              last_week_pct = EXCLUDED.last_week_pct,
                              last_year_pct = EXCLUDED.last_year_pct
                """,
                (dam_id, report_date, clean(row[3]), clean(row[4]), clean(row[5])),
            )

        conn.commit()
        total_rows += len(df)
        print(f"Region {region}: {len(df)} dams loaded ({report_date})")
    except Exception as e:
        conn.rollback()
        print(f"Region {region}: failed -> {e}")

    time.sleep(1)

print(f"\nDone. {total_rows} dam records processed.")
cur.close()
conn.close()