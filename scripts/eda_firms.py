"""EDA question: on which date were the most fires detected?"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "processed"

df = pd.read_csv(FOLDER / "firms_api_clean.csv")

per_day = df.groupby("acq_date").size()
print("Fire detections per day:")
print(per_day)
print(f"Finding: most detections on {per_day.idxmax()} ({per_day.max()} of {len(df)})")

print("Average fire power (frp) by confidence:")
print(df.groupby("confidence")["frp"].mean().round(2))

per_day.plot(kind="bar", title="Fire detections per day")
plt.xlabel("Date")
plt.ylabel("Detections")
plt.tight_layout()
plt.savefig(FOLDER / "fires_per_day.png")
plt.show()
