CREATE TABLE dams (
    dam_id          SERIAL PRIMARY KEY,
    region          VARCHAR(2) NOT NULL,
    dam_name        VARCHAR(100) NOT NULL,
    river           VARCHAR(150),
    fsc_million_m3  NUMERIC(10,1),
    UNIQUE (region, dam_name)
);

CREATE TABLE dam_levels (
    level_id        SERIAL PRIMARY KEY,
    dam_id          INT NOT NULL REFERENCES dams(dam_id),
    report_date     DATE NOT NULL,
    this_week_pct   NUMERIC(5,1),
    last_week_pct   NUMERIC(5,1),
    last_year_pct   NUMERIC(5,1),
    UNIQUE (dam_id, report_date)
);

CREATE OR REPLACE VIEW latest_levels AS
SELECT
    d.region,
    d.dam_name,
    d.river,
    d.fsc_million_m3,
    l.report_date,
    l.this_week_pct,
    l.last_week_pct,
    l.last_year_pct,
    ROUND(l.this_week_pct - l.last_week_pct, 1) AS change_vs_last_week,
    ROUND(l.this_week_pct - l.last_year_pct, 1) AS change_vs_last_year
FROM dam_levels l
JOIN dams d ON d.dam_id = l.dam_id
WHERE l.report_date = (SELECT MAX(report_date) FROM dam_levels);

CREATE OR REPLACE VIEW region_summary AS
SELECT
    region,
    COUNT(*) AS dams,
    ROUND(SUM(fsc_million_m3), 1) AS total_fsc_million_m3,
    ROUND(AVG(this_week_pct), 1) AS avg_this_week_pct,
    ROUND(AVG(last_year_pct), 1) AS avg_last_year_pct
FROM latest_levels
GROUP BY region
ORDER BY region;

CREATE OR REPLACE VIEW lowest_dams AS
SELECT dam_name, region, river, this_week_pct, last_year_pct, change_vs_last_year
FROM latest_levels
WHERE this_week_pct IS NOT NULL
  AND NOT (this_week_pct = 0 AND last_year_pct = 0)
ORDER BY this_week_pct ASC
LIMIT 10;