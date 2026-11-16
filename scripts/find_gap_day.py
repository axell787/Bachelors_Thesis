from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

m = pd.read_csv(ROOT / "data/raw/hdf_metadata.csv",
                parse_dates=["start_datetime", "end_datetime"])
#keep may-september sequences of the study years
m = m[m.start_datetime.dt.month.between(5, 9)
      & m.start_datetime.dt.year.between(2014, 2019)].copy()

m["day"] = m.start_datetime.dt.normalize()
#per day
d = m.groupby("day").agg(n_seq=("id", "size"), frames=("run_length", "sum"))
gap_days = d[(d.n_seq > 1) & (d.frames < 288)]

print("Days with a gap inside the day:", len(gap_days))
print(gap_days.head(10).to_string())
#show the sequences of day with a biggest gap
biggest_gap = gap_days.index[6]
print("\nSequences of", biggest_gap.date())
print(m[m.day == biggest_gap][["id", "start_datetime", "end_datetime", "run_length"]].to_string())