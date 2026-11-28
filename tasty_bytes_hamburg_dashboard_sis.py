"""
Tasty Bytes — Hamburg Sales & Weather Dashboard (Streamlit in Snowflake)
=========================================================================
Snowflake theme: Snowflake blue #29B5E8, deep navy #0C1B33, clean sans type.

Runs INSIDE Snowflake (Snowsight → Projects → Streamlit). Data comes from
the active Snowpark session — no secrets, no external connection.

Objects used (all in TASTY_BYTES):
  HARMONIZED.WEATHER_HAMBURG_DT  (date_valid_std, avg_temperature_celsius,
                                  avg_precipitation_mm, max_wind_speed_mph)
  HARMONIZED.SALES_HAMBURG_DT    (daily Hamburg sales — see SALES_SQL note)

Deploy: create a Streamlit app in TASTY_BYTES.ANALYTICS, paste this file as
the app code, warehouse COMPUTE_WH, then Run.
"""

import numpy as np
import pandas as pd
import streamlit as st
from snowflake.snowpark.context import get_active_session

# ----------------------------------------------------------------------------
# Snowflake theme
# ----------------------------------------------------------------------------
SNOW_BLUE = "#29B5E8"
SNOW_NAVY = "#0C1B33"
SNOW_MID = "#11567F"
SNOW_BG = "#F7FAFC"
SNOW_CARD = "#FFFFFF"

st.set_page_config(page_title="Tasty Bytes · Hamburg Insights", layout="wide")

st.markdown(
    f"""
    <style>
      html, body, [class*="css"] {{
        font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif;
        color: {SNOW_NAVY};
      }}
      .stApp {{ background: {SNOW_BG}; }}
      h1, h2, h3 {{ color: {SNOW_NAVY}; font-weight: 700; letter-spacing: -0.01em; }}
      .snow-header {{
        background: linear-gradient(90deg, {SNOW_NAVY} 0%, {SNOW_MID} 70%, {SNOW_BLUE} 130%);
        border-radius: 14px; padding: 26px 30px; margin-bottom: 18px;
      }}
      .snow-header h1 {{ color: #FFFFFF; margin: 0; font-size: 30px; }}
      .snow-header p {{ color: #BFE7F9; margin: 6px 0 0 0; font-size: 15px; }}
      .snow-card {{
        background: {SNOW_CARD}; border: 1px solid #DCEBF5; border-top: 4px solid {SNOW_BLUE};
        border-radius: 12px; padding: 16px 18px; box-shadow: 0 1px 3px rgba(12,27,51,.06);
      }}
      .snow-card .label {{ font-size: 12px; font-weight: 600; text-transform: uppercase;
                           letter-spacing: .08em; color: {SNOW_MID}; }}
      .snow-card .value {{ font-size: 30px; font-weight: 800; color: {SNOW_NAVY}; line-height: 1.15; }}
      .snow-card .sub {{ font-size: 13px; color: #5B7186; }}
      div[data-testid="stMetric"] {{
        background: {SNOW_CARD}; border: 1px solid #DCEBF5; border-radius: 12px; padding: 10px 14px;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Data — live from the Snowflake session
# ----------------------------------------------------------------------------
WEATHER_SQL = """
SELECT date_valid_std        AS date,
       avg_temperature_celsius,
       avg_precipitation_mm,
       max_wind_speed_mph
FROM   TASTY_BYTES.HARMONIZED.WEATHER_HAMBURG_DT
ORDER  BY date_valid_std
"""

# SALES_HAMBURG_DT columns (verified in his account 28 Nov 2026):
# ORDER_DATE (TIMESTAMP_NTZ), DAILY_SALES (NUMBER), NUM_ORDERS.
SALES_SQL = """
SELECT order_date AS date, daily_sales AS sales
FROM   TASTY_BYTES.HARMONIZED.SALES_HAMBURG_DT
ORDER  BY order_date
"""


@st.cache_data(ttl=600, show_spinner=False)
def load_data():
    session = get_active_session()
    weather = session.sql(WEATHER_SQL).to_pandas()
    sales = session.sql(SALES_SQL).to_pandas()
    weather.columns = [c.lower() for c in weather.columns]
    sales.columns = [c.lower() for c in sales.columns]
    weather["date"] = pd.to_datetime(weather["date"])
    sales["date"] = pd.to_datetime(sales["date"])
    return weather, sales


try:
    weather_df, sales_df = load_data()
    df = sales_df.merge(weather_df, on="date", how="inner").sort_values("date")
    LIVE = True
except Exception as exc:  # keep the app up and say what failed
    st.error(f"Live data failed to load: {exc}")
    LIVE = False
    df = pd.DataFrame()

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.markdown(
    """
    <div class="snow-header">
      <h1>Tasty Bytes — Hamburg Insights</h1>
      <p>Daily sales and weather for Hamburg &middot; Semantic view: HAMBURG_INSIGHTS_SV &middot; Agent: TASTY_BYTES_SALES_ANALYST</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if LIVE and not df.empty:
    # ------------------------------------------------------------------
    # Sidebar filters
    # ------------------------------------------------------------------
    with st.sidebar:
        st.markdown("### Filters")
        min_d, max_d = df["date"].min().date(), df["date"].max().date()
        start, end = st.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
        temp_band = st.slider(
            "Min avg temperature (°C)",
            float(df["avg_temperature_celsius"].min()),
            float(df["avg_temperature_celsius"].max()),
            float(df["avg_temperature_celsius"].min()),
        )
        dry_only = st.checkbox("Dry days only (no rain)", value=False)

    f = df[(df["date"].dt.date >= start) & (df["date"].dt.date <= end)
           & (df["avg_temperature_celsius"] >= temp_band)]
    if dry_only:
        f = f[f["avg_precipitation_mm"] == 0]

    # ------------------------------------------------------------------
    # KPI cards
    # ------------------------------------------------------------------
    def card(col, label, value, sub):
        col.markdown(
            f'<div class="snow-card"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="sub">{sub}</div></div>',
            unsafe_allow_html=True,
        )

    c1, c2, c3, c4 = st.columns(4)
    card(c1, "Total sales", f"${f['sales'].sum():,.0f}", f"{len(f):,} days in view")
    card(c2, "Avg daily sales", f"${f['sales'].mean():,.0f}", "per day, filtered range")
    card(c3, "Avg temperature", f"{f['avg_temperature_celsius'].mean():.1f} °C", "Hamburg, daily mean")
    card(c4, "Rainy days", f"{(f['avg_precipitation_mm'] > 0).sum():,}",
         f"avg {f['avg_precipitation_mm'].mean():.1f} mm on wet days")

    st.markdown("")

    # ------------------------------------------------------------------
    # Charts
    # ------------------------------------------------------------------
    left, right = st.columns(2)
    with left:
        st.subheader("Daily sales")
        st.line_chart(f.set_index("date")["sales"], color=SNOW_BLUE, height=300)
    with right:
        st.subheader("Temperature & rainfall")
        st.line_chart(
            f.set_index("date")[["avg_temperature_celsius", "avg_precipitation_mm"]],
            color=[SNOW_MID, SNOW_BLUE], height=300,
        )

    st.subheader("Does weather move sales?")
    corr = f[["sales", "avg_temperature_celsius", "avg_precipitation_mm",
              "max_wind_speed_mph"]].corr()["sales"]
    cc1, cc2, cc3 = st.columns(3)
    cc1.metric("Sales vs temperature", f"{corr['avg_temperature_celsius']:+.2f}")
    cc2.metric("Sales vs rainfall", f"{corr['avg_precipitation_mm']:+.2f}")
    cc3.metric("Sales vs wind", f"{corr['max_wind_speed_mph']:+.2f}")
    st.scatter_chart(f, x="avg_temperature_celsius", y="sales", color=SNOW_BLUE, height=320)

    # ------------------------------------------------------------------
    # Table
    # ------------------------------------------------------------------
    st.subheader("Daily detail")
    show = f.rename(columns={
        "date": "Date", "sales": "Sales ($)", "avg_temperature_celsius": "Avg temp (°C)",
        "avg_precipitation_mm": "Precipitation (mm)", "max_wind_speed_mph": "Max wind (mph)",
    })
    st.dataframe(show, use_container_width=True, hide_index=True)
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False),
                       file_name="hamburg_sales_weather.csv", mime="text/csv")
elif LIVE:
    st.warning("The sales and weather tables returned no overlapping dates — check the SALES_SQL columns at the top of the app.")
