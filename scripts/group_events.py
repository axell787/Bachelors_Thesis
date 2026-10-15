from pathlib import Path
import pandas as pd

df = pd.read_csv("../data/raw/hdf_metadata.csv",
                 parse_dates=["start_datetime", "end_datetime"])

#may-september
df = df[df.start_datetime.dt.month.between(5, 9)].copy()
df["year"] = df.start_datetime.dt.year
part = {2014: "train", 2015: "train", 2016: "train",
        2017: "val", 2018: "test", 2019: "test"}
df["part"] = df.year.map(part)
df = df.dropna(subset=["part"]).sort_values("start_datetime").reset_index(drop=True)
df["windows"] = (df.run_length - 11).clip(lower=0)

gap = (df.start_datetime - df.end_datetime.shift()).dt.total_seconds() / 60

#gaps distribution
bins = [0, 5, 10, 30, 60, 120, 360, 1440, float("inf")]
print("gaps (min):")
print(pd.cut(gap.dropna(), bins=bins).value_counts().sort_index().to_string())

#count of events by thresholds
for thr in [5, 30, 60, 180]:
    ev = (gap > thr).cumsum()
    tmp = df.assign(event_id=ev)
    g = tmp.groupby("event_id").agg(part=("part", "first"),
                                    n_part=("part", "nunique"),
                                    seq=("id", "size"))
    print(f"\nthreshold {thr} min: {len(g)} events; "
          f"events in more partitions: {(g.n_part > 1).sum()}")
    print(g.groupby("part").size().to_string())

#threshold = 5 test manifest
THR = 5
df["event_id"] = (gap > THR).cumsum()
Path("../manifests").mkdir(exist_ok=True)
df[["id", "event_id", "part", "start_datetime", "end_datetime",
    "run_length"]].to_csv("../manifests/events_provisional.csv", index=False)