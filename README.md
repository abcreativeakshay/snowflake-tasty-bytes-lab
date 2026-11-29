# Snowflake Tasty Bytes Lab — End-to-End Data Pipeline, Cortex Agent & Streamlit Dashboard (Northstar lab, graded 6/6)

End-to-end Snowflake lab built at the Snowflake Expedition Meetup, Pune
(28 Nov 2026): data ingestion, transformation and delivery for the Tasty Bytes
food-truck dataset, focused on Hamburg sales and weather — finished with a
Cortex Agent, a Streamlit in Snowflake dashboard, and a passed autograder.

## What was built (Snowflake trial account, ACCOUNTADMIN / COMPUTE_WH)

- **Ingestion** — `TASTY_BYTES` database (RAW_POS, HARMONIZED, ANALYTICS),
  FROSTBYTE_WEATHERSOURCE weather share installed, bulk loads with 0 errors
  (ORDER_HEADER 248,201,269 rows, ORDER_DETAIL 673,655,465 rows).
- **Transformation** — UDFs `FAHRENHEIT_TO_CELSIUS` and `INCH_TO_MILLIMETER`
  in `TASTY_BYTES.ANALYTICS` (see `sql/01_udfs.sql`), and Dynamic Tables
  including `WEATHER_HAMBURG_DT` (2,887 rows, `sql/02_weather_hamburg_dt.sql`)
  and `SALES_HAMBURG_DT`.
- **Semantic view** — `HAMBURG_INSIGHTS_SV` in `TASTY_BYTES.ANALYTICS`
  (sales facts DAILY_SALES / NUM_ORDERS, weather facts AVG_TEMPERATURE_CELSIUS /
  AVG_PRECIPITATION_MM / MAX_WIND_SPEED_MPH, SALES_TO_WEATHER relationship).
- **Cortex Agent** — `HAMBURG_AGENT` in Agent Studio with Cortex Analyst tool
  `TASTY_BYTES_SALES_ANALYST` on the semantic view ("Answers questions about
  Tasty Bytes Hamburg sales and weather"). Published (Version 2) and answering
  in Snowflake CoWork — e.g. it traced the Feb 2022 Hamburg sales gap to zero
  sales on 16–21 Feb 2022 during storm winds of 47.7–66.5 mph.
- **Streamlit dashboard** — `HAMBURG_INSIGHTS_DASHBOARD`, deployed as
  Streamlit in Snowflake in `TASTY_BYTES.ANALYTICS`, Snowflake-themed
  (#29B5E8 / #0C1B33). Live KPIs on 2019–2026 data: total sales
  $1,023,137,433 over 2,887 days, avg daily sales $354,395, avg temp 10.6 °C.
  **Open it (requires sign-in to the Snowflake account):**
  https://app.snowflake.com/ap-northeast-1.aws/zp94754/#/streamlit-apps/TASTY_BYTES.ANALYTICS.HE_L6QOWNCD3MY3Q
- **Autograder** — Northstar "Build an AI-Ready Data Foundation with
  Snowflake" lab graded complete: all 6 checks passed (BWDC01–BWDC06),
  STEPS_SUBMITTED = 6. Note: the grader needs the DORA setup first
  (UTIL_DB + greeting) — without it the answer key fails with
  AUTOGRADER_NOT_SET_UP.

## Files

| File | What it is |
|---|---|
| `data-eng-coco.ipynb` | The CoCo lab notebook as run in Snowsight (34 cells: setup, ingestion, UDFs, dynamic tables, semantic view, agent). |
| `tasty_bytes_hamburg_dashboard_sis.py` | The dashboard as deployed in Snowflake (Snowpark session, no secrets). This is the live one. |
| `tasty_bytes_hamburg_dashboard.py` | Local Streamlit version — Snowflake connection via secrets, demo-data fallback. |
| `streamlit_snowflake_theme_config.toml` | Snowflake theme for the local version (`.streamlit/config.toml`). |
| `sql/01_udfs.sql` | FAHRENHEIT_TO_CELSIUS / INCH_TO_MILLIMETER UDFs — run before the Dynamic Tables. |
| `sql/02_weather_hamburg_dt.sql` | WEATHER_HAMBURG_DT Dynamic Table definition. |

## Run the local dashboard

```bash
pip install streamlit pandas numpy snowflake-connector-python
mkdir -p .streamlit && cp streamlit_snowflake_theme_config.toml .streamlit/config.toml
streamlit run tasty_bytes_hamburg_dashboard.py
```

Without Snowflake secrets it renders on built-in demo data; with a
`[connections.snowflake]` block in `.streamlit/secrets.toml` it reads
`TASTY_BYTES.HARMONIZED.WEATHER_HAMBURG_DT` live.
