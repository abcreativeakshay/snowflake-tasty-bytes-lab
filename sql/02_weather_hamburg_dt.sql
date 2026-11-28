-- Tasty Bytes — Hamburg weather Dynamic Table
-- Daily Hamburg weather in metric units, refreshed with a 1-day target lag.
-- Depends on: TASTY_BYTES.HARMONIZED.DAILY_WEATHER_DT and the UDFs in
-- 01_udfs.sql. Verified populated in the lab account (2,887 rows).

CREATE OR REPLACE DYNAMIC TABLE TASTY_BYTES.HARMONIZED.WEATHER_HAMBURG_DT
    TARGET_LAG = '1 day'
    WAREHOUSE = COMPUTE_WH
AS
SELECT
    date_valid_std,
    MAX(TASTY_BYTES.ANALYTICS.FAHRENHEIT_TO_CELSIUS(avg_temperature_air_2m_f)) AS avg_temperature_celsius,
    MAX(TASTY_BYTES.ANALYTICS.INCH_TO_MILLIMETER(tot_precipitation_in))        AS avg_precipitation_mm,
    MAX(max_wind_speed_100m_mph)                                                AS max_wind_speed_mph
FROM TASTY_BYTES.HARMONIZED.DAILY_WEATHER_DT
WHERE city = 'Hamburg'
GROUP BY date_valid_std;
