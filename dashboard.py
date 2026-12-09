import pandas as pd
import streamlit as st
from db import get_connection

st.set_page_config(page_title="SA Dam Levels", layout="wide")
st.title("South African Dam Levels Dashboard")


def load(query):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query)
    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    cur.close()
    conn.close()
    df = pd.DataFrame(rows, columns=cols)
    for col in df.columns:
        if df[col].dtype == object:
            try:
                df[col] = df[col].astype(float)
            except (ValueError, TypeError):
                pass
    return df


latest = load("SELECT * FROM latest_levels ORDER BY region, dam_name;")
regions = load("SELECT * FROM region_summary;")
lowest = load("SELECT * FROM lowest_dams;")

report_date = latest["report_date"].iloc[0]
st.caption(f"Source: Department of Water and Sanitation weekly report, {report_date}")

col1, col2, col3 = st.columns(3)
col1.metric("Dams tracked", len(latest))
col2.metric("Average level this week", f"{latest['this_week_pct'].mean():.1f}%")
col3.metric(
    "Change vs last year",
    f"{latest['change_vs_last_year'].mean():+.1f}%",
)

left, right = st.columns(2)

with left:
    st.subheader("Average level by drainage region (%)")
    st.bar_chart(regions.set_index("region")["avg_this_week_pct"])

with right:
    st.subheader("10 lowest dams this week")
    st.dataframe(
        lowest[["dam_name", "region", "this_week_pct", "last_year_pct"]],
        hide_index=True,
    )

st.subheader("All dams")
selected = st.multiselect(
    "Filter by drainage region", sorted(latest["region"].unique())
)
table = latest if not selected else latest[latest["region"].isin(selected)]
st.dataframe(
    table[
        [
            "region",
            "dam_name",
            "river",
            "fsc_million_m3",
            "this_week_pct",
            "last_week_pct",
            "last_year_pct",
        ]
    ],
    hide_index=True,
)