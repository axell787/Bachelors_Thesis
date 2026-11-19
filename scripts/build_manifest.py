import argparse
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

#command-line options
ap = argparse.ArgumentParser()
#gap (minutes) above which a new event starts
ap.add_argument("--thr", type=int, default=30)
#folder with the unpacked .hdf5 files
ap.add_argument("--hdf5-dir", default=str(ROOT / "data/hdf5/hdf_archives"))
#output manifest
ap.add_argument("--out", default=str(ROOT / "manifests/manifest_sequences.csv"))
args = ap.parse_args()

meta = pd.read_csv(ROOT / "data/raw/hdf_metadata.csv",
                   parse_dates=["start_datetime", "end_datetime"])

df = meta[meta.start_datetime.dt.month.between(5, 9)
          & meta.start_datetime.dt.year.between(2014, 2019)].copy()
df = df.sort_values("start_datetime").reset_index(drop=True)

year_to_part = {2014: "train", 2015: "train", 2016: "train",
                2017: "val", 2018: "test", 2019: "test"}
df["part"] = df.start_datetime.dt.year.map(year_to_part)

#day of each sequence and the file that holds it
df["day"] = df.start_datetime.dt.normalize()
df["file"] = df.day.dt.strftime("%Y%m%d") + ".hdf5"
df["key"] = df.groupby("day").cumcount().astype(str)

gap = (df.start_datetime - df.end_datetime.shift()).dt.total_seconds() / 60
df["gap_before_min"] = gap
df["event_id"] = (gap > args.thr).cumsum()
df["n_windows"] = (df.run_length - 11).clip(lower=0)

#check 1: no event may touch more than one partition
leak = df.groupby("event_id").part.nunique()
print("Events spanning more than one partition:", int((leak > 1).sum()))

#check 2: every needed file must exist in the unpacked folder
need = set(df.file)
have = {p.name for p in Path(args.hdf5_dir).glob("*.hdf5")}
print("Days needed:", len(need), "| files found:", len(have & need),
      "| missing:", sorted(need - have)[:10])

#summary per partition
print("\nThreshold:", args.thr, "min")
print(df.groupby("part").agg(sequences=("id", "size"),
                             events=("event_id", "nunique"),
                             frames=("run_length", "sum"),
                             windows=("n_windows", "sum")).to_string())

junctions = int((gap == 5).sum())
print("\nMidnight junctions (gap == 5 min):", junctions,
      "| windows lost if not crossing: up to", 11 * junctions,
      "of", int(df.n_windows.sum()))

Path(args.out).parent.mkdir(exist_ok=True)
df[["id", "event_id", "part", "file", "key", "start_datetime", "end_datetime",
    "run_length", "n_windows", "gap_before_min"]].to_csv(args.out, index=False)
print("Saved:", args.out)