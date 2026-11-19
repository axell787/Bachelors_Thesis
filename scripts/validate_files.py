import sys
from pathlib import Path
import h5py
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/hdf5/hdf_archives"

meta = pd.read_csv(ROOT / "data/raw/hdf_metadata.csv",
                   parse_dates=["start_datetime", "end_datetime"])
#day on which each sequence starts
meta["day"] = meta.start_datetime.dt.normalize()

problems = []   # list for everything that does not match
n_files = 0
for path in sorted(folder.glob("*.hdf5")):
    n_files += 1
    day = pd.to_datetime(path.stem, format="%Y%m%d")
    rows = (meta[meta.day == day].sort_values("start_datetime").reset_index(drop=True))
    with h5py.File(path, "r") as f:
        keys = sorted(f.keys(), key=int)
        if keys != [str(i) for i in range(len(rows))]:
            problems.append((path.name, f"datasets {keys} vs {len(rows)} CSV sequences"))
            continue
        for i, r in rows.iterrows():
            shape = f[str(i)].shape
            if shape != (r.run_length, 480, 480):
                problems.append((path.name, f"dataset {i}: shape {shape}, CSV run_length {r.run_length}"))

print("files checked:", n_files)
print("problems found:", len(problems))
for name, msg in problems[:30]:
    print(" ", name, "-", msg)