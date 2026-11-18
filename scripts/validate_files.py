# sys: read the data folder from the command line
import sys
# Path gives OS-independent file paths
from pathlib import Path
# h5py: reads HDF5 files
import h5py
# pandas: tables and date handling
import pandas as pd

# Project root = parent of the "scripts" folder
ROOT = Path(__file__).resolve().parents[1]
# Folder with the unpacked .hdf5 files (command-line argument or default)
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/hdf5/hdf_archives"

# Read the metadata CSV and parse the datetime columns
meta = pd.read_csv(ROOT / "data/raw/hdf_metadata.csv",
                   parse_dates=["start_datetime", "end_datetime"])
# Day on which each sequence starts
meta["day"] = meta.start_datetime.dt.normalize()

problems = []   # list of (file, description) for everything that does not match
n_files = 0
for path in sorted(folder.glob("*.hdf5")):
    n_files += 1
    # The file name is YYYYMMDD.hdf5, so the stem gives the day
    day = pd.to_datetime(path.stem, format="%Y%m%d")
    # Sequences of this day in time order, renumbered 0, 1, 2, ...
    rows = (meta[meta.day == day].sort_values("start_datetime").reset_index(drop=True))
    with h5py.File(path, "r") as f:
        keys = sorted(f.keys(), key=int)
        # The dataset names must be exactly 0..N-1, with N = number of sequences in the CSV
        if keys != [str(i) for i in range(len(rows))]:
            problems.append((path.name, f"datasets {keys} vs {len(rows)} CSV sequences"))
            continue
        # Each dataset must have the shape (run_length, 480, 480)
        for i, r in rows.iterrows():
            shape = f[str(i)].shape
            if shape != (r.run_length, 480, 480):
                problems.append((path.name, f"dataset {i}: shape {shape}, CSV run_length {r.run_length}"))

# Summary
print("Files checked:", n_files)
print("Problems found:", len(problems))
for name, msg in problems[:30]:
    print(" ", name, "-", msg)