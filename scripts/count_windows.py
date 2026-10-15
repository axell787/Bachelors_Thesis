from pathlib import Path
import pandas as pd

df = pd.read_csv(Path("../data/raw/hdf_metadata.csv"),
                 parse_dates=["start_datetime", "end_datetime"])

df["year"] = df.start_datetime.dt.year
df["month"] = df.start_datetime.dt.month

#only may-september
warm = df[df.month.between(5, 9)].copy()

def partition(y):
    if 2014 <= y <= 2016: return "train"
    if y == 2017: return "val"
    if y in (2018, 2019): return "test"
    return None

warm["part"] = warm.year.map(partition)
warm = warm.dropna(subset=["part"])

#window of 12 frames -> L-11 windows to sequence
warm["windows"] = (warm.run_length - 11).clip(lower=0)

print("sequences by years, may-spetember:")
print(warm.groupby("year").size().to_string())

print("\nsummary:")
print(warm.groupby("part").agg(
    sequences=("id", "size"),
    frames=("run_length", "sum"),
    windows=("windows", "sum"),
).to_string())

#windows between neighboring sequences
w = warm.sort_values("start_datetime")
gap = (w.start_datetime - w.end_datetime.shift()).dt.total_seconds() / 60
print("\nwindows between sequences (min), quantiles:")
print(gap.describe(percentiles=[.1, .25, .5, .75, .9]).to_string())