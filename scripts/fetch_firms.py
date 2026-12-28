import io
import os
import sys
import time

import pandas as pd
import requests
from pydantic import SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# Let Python find the project's own "src" folder
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.validation.models import FireAlert

# 1. Read the secret key from .env
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=os.path.join(ROOT, ".env"), extra="ignore")
    firms_map_key: SecretStr   # read from FIRMS_MAP_KEY

KEY = Settings().firms_map_key.get_secret_value()

# 2. Ask the API for data
SOURCE = "VIIRS_NOAA20_NRT"   # which satellite
AREA = "112,-44,154,-10"       # box around Australia: west,south,east,north
DAYS = 5                       # 1 to 5
url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{KEY}/{SOURCE}/{AREA}/{DAYS}"

# Try 3 times. Never print the URL or the error text: both contain the key.
for attempt in range(1, 4):
    try:
        response = requests.get(url, timeout=60)
        status = response.status_code
    except requests.RequestException:
        status = "no connection"
    print("Status:", status)
    if status not in ("no connection", 429, 500, 502, 503, 504):
        break
    if attempt == 3:
        raise SystemExit("API failed after 3 attempts")
    time.sleep(5 * attempt)

if status != 200 or not response.text.startswith("latitude"):
    raise SystemExit(f"API error {status}: check your key and parameters")

# 3. Put the answer in a pandas table and clean it
df = pd.read_csv(io.StringIO(response.text), dtype={"acq_time": str})
print("Downloaded rows:", len(df))
start = len(df)
df = df.drop_duplicates(subset=["latitude", "longitude", "acq_date", "acq_time"])
print("Duplicates removed:", start - len(df))
df["acq_date"] = pd.to_datetime(df["acq_date"], errors="coerce")   # text to date
start = len(df)
df = df.dropna(subset=["latitude", "longitude", "acq_date", "confidence"])
print("Missing-value rows removed:", start - len(df))
print("Rows after cleaning:", len(df))

# 4. Check every row with Pydantic
good, bad = [], []
for row in df.to_dict(orient="records"):
    try:
        FireAlert.model_validate({**row, "alert_date": row["acq_date"]})
        good.append(row)
    except ValidationError as error:
        bad.append({**row, "reason": str(error)})

# 5. Save to CSV files
folder = os.path.join(ROOT, "data", "processed")
os.makedirs(folder, exist_ok=True)
pd.DataFrame(good, columns=df.columns).to_csv(os.path.join(folder, "firms_api_clean.csv"), index=False)
pd.DataFrame(bad, columns=[*df.columns, "reason"]).to_csv(os.path.join(folder, "firms_api_rejected.csv"), index=False)
print("Valid rows saved:", len(good))
print("Rejected rows:", len(bad))

# 6. Reload the saved file to prove it works
saved = pd.read_csv(os.path.join(folder, "firms_api_clean.csv"))
print("Reloaded rows:", len(saved))
print(saved.groupby("confidence").size())