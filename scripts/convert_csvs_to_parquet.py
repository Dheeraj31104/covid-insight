"""Convert the 14 raw CSVs to parquet for deployment.

Run once: writes <project_root>/data/<name>.parquet for every CSV at project root.
Drops nothing; just changes the on-disk format. Typical 5–10× size reduction.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "data"
OUT.mkdir(exist_ok=True)

csv_files = sorted(p for p in BASE.glob("*.csv") if not p.name.startswith("."))
print(f"Found {len(csv_files)} CSVs at project root")

total_csv = 0
total_pq = 0
for csv in csv_files:
    df = pd.read_csv(csv, low_memory=False)
    pq = OUT / f"{csv.stem}.parquet"
    df.to_parquet(pq, compression="snappy", index=False)
    csv_size = csv.stat().st_size
    pq_size = pq.stat().st_size
    total_csv += csv_size
    total_pq += pq_size
    print(f"  {csv.name:40s}  {csv_size/1e6:7.1f} MB  →  {pq.name:40s}  {pq_size/1e6:7.1f} MB  ({pq_size/csv_size*100:4.1f}%)")

print(f"\nTotal: {total_csv/1e6:.1f} MB CSV → {total_pq/1e6:.1f} MB Parquet ({total_pq/total_csv*100:.1f}%)")
