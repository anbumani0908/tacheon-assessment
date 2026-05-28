-- ============================================================
-- Weather Pipeline: Summary Queries
-- Project: regal-groove-481610-r3
-- Dataset: weather_pipeline
-- Table:   hourly_weather
-- ============================================================


-- 1. Daily summary: avg/min/max temperature and total rainfall per day
SELECT
    DATE(timestamp)                        AS date,
    city,
    ROUND(AVG(temperature_c), 1)           AS avg_temp_c,
    ROUND(MIN(temperature_c), 1)           AS min_temp_c,
    ROUND(MAX(temperature_c), 1)           AS max_temp_c,
    ROUND(SUM(precipitation_mm), 2)        AS total_rainfall_mm,
    COUNTIF(is_rainy)                      AS rainy_hours,
    MODE(weather_description)              AS most_common_condition
FROM
    `regal-groove-481610-r3.weather_pipeline.hourly_weather`
GROUP BY
    date, city
ORDER BY
    date DESC;


-- 2. Temperature category breakdown: how many hours in each category
SELECT
    temperature_category,
    COUNT(*)                               AS hours,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct_of_total
FROM
    `regal-groove-481610-r3.weather_pipeline.hourly_weather`
GROUP BY
    temperature_category
ORDER BY
    hours DESC;


-- 3. Hottest hours in the dataset (top 10)
SELECT
    timestamp,
    temperature_c,
    humidity_pct,
    weather_description
FROM
    `regal-groove-481610-r3.weather_pipeline.hourly_weather`
ORDER BY
    temperature_c DESC
LIMIT 10;


-- 4. Rainy days summary
SELECT
    DATE(timestamp)                        AS date,
    ROUND(SUM(precipitation_mm), 2)        AS total_rainfall_mm,
    COUNTIF(is_rainy)                      AS rainy_hours
FROM
    `regal-groove-481610-r3.weather_pipeline.hourly_weather`
WHERE
    is_rainy = TRUE
GROUP BY
    date
ORDER BY
    total_rainfall_mm DESC;
