CREATE TABLE IF NOT EXISTS dim_series (
    series_id INTEGER PRIMARY KEY,
    series_name TEXT,
    source TEXT
);

CREATE TABLE IF NOT EXISTS fact_series_value (
    series_id INTEGER NOT NULL,
    ref_date DATE NOT NULL,
    value NUMERIC,
    PRIMARY KEY (series_id, ref_date),
    CONSTRAINT fk_series
        FOREIGN KEY (series_id)
        REFERENCES dim_series(series_id)
);
