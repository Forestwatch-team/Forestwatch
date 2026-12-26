import os
import sys

import pandas as pd
import psycopg

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)  # lets "from src..." work when run from scripts/

from etl_pipeline import CONN_STR, save_csv, validate_rows  # reuses helpers from Step 3
from src.validation.models import FireAlert, ForestLoss


def export_table(query, model, clean_name, reject_name, dedupe_cols=None):
    with psycopg.connect(CONN_STR) as conn:
        df = pd.read_sql(query, conn)

    if dedupe_cols:
        before = len(df)
        df = df.drop_duplicates(subset=dedupe_cols)
        print(f"Removed {before - len(df)} duplicate rows from {clean_name} source.")

    valid, rejected = validate_rows(df.to_dict(orient="records"), model)
    save_csv(valid, clean_name)
    save_csv(rejected, reject_name)
    print(f"{clean_name}: {len(valid)} valid, {len(rejected)} rejected")


if __name__ == "__main__":
    export_table(
        "SELECT region, country, year, area_ha FROM forest_loss",
        ForestLoss,
        "forest_loss_clean.csv",
        "forest_loss_rejected.csv",
    )

    export_table(
        """
        SELECT latitude, longitude, confidence,
               acq_date AS alert_date, acq_time
        FROM fire_alerts
        """,
        FireAlert,
        "fire_alerts_clean.csv",
        "fire_alerts_rejected.csv",
        dedupe_cols=["latitude", "longitude", "alert_date", "acq_time"],
    )