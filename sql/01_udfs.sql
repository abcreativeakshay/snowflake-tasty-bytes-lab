-- Tasty Bytes — unit-conversion UDFs (TASTY_BYTES.ANALYTICS)
-- These are the prerequisite step for the Dynamic Tables: WEATHER_HAMBURG_DT
-- fails with "Unknown function 'TASTY_BYTES.ANALYTICS.FAHRENHEIT_TO_CELSIUS'"
-- until these exist.
-- Verified in the lab account: 212°F -> 100, 98.6°F -> 37, -40°F -> -40;
-- 1 in -> 25.4 mm, 2.5 in -> 63.5 mm.

CREATE OR REPLACE FUNCTION TASTY_BYTES.ANALYTICS.FAHRENHEIT_TO_CELSIUS(temp_f NUMBER(35,4))
RETURNS NUMBER(35,4)
AS
$$
    (temp_f - 32) * (5/9)
$$;

CREATE OR REPLACE FUNCTION TASTY_BYTES.ANALYTICS.INCH_TO_MILLIMETER(inch NUMBER(35,4))
RETURNS NUMBER(35,4)
AS
$$
    inch * 25.4
$$;
