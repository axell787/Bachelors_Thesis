import sys
from pathlib import Path
import h5py
import numpy as np
import pandas as pd
from PIL import Image

path = Path(sys.argv[1])
#if len(sys.argv) > 1:
#    path = Path(sys.argv[1])
#else:
#    path = Path("../data/raw/20140805.hdf5")
print(path)
day = pd.to_datetime(path.stem, format="%Y%m%d")
print(day)

meta = pd.read_csv("../data/raw/hdf_metadata.csv",
                   parse_dates=["start_datetime", "end_datetime"])

rows = meta[meta.start_datetime.dt.normalize() == day].copy()
# frame index = minutes since midnight / 5
rows["i0"] = ((rows.start_datetime - day).dt.total_seconds() // 300).astype(int)
rows["i1"] = ((rows.end_datetime - day).dt.total_seconds() // 300).astype(int)
rows["n_from_idx"] = rows.i1 - rows.i0 + 1
print(rows[["id", "start_datetime", "end_datetime", "run_length",
            "i0", "i1", "n_from_idx"]].to_string())

mask = np.array(Image.open("../data/raw/mask.png")) == 1
print("\nvalid pixels in mask:", int(mask.sum()), "of", mask.size)

with h5py.File(path, "r") as f:
    ds = f["0"]
    n = ds.shape[0]
    #the number of frames in the file with the number in CSV for this day
    print("frames in file:", n, "| frames in CSV sequences of this day:", int(rows.run_length.sum()))
    nz_in = np.zeros(n, dtype=int)
    nz_out = np.zeros(n, dtype=int)
    vmax = np.zeros(n, dtype=float)
    #all frames of the day
    for i in range(n):
        fr = ds[i].astype(np.float32)
        nz_in[i] = int((fr[mask] != 0).sum())
        nz_out[i] = int((fr[~mask] != 0).sum())
        vmax[i] = float(fr[mask].max())

in_seq = np.zeros(n, dtype=bool)
for _, r in rows.iterrows():
    in_seq[r.i0:r.i1 + 1] = True

empty = nz_in == 0
print(f"\nframes in CSV sequences: {int(in_seq.sum())}, "
      f"all-zero inside mask: {int((empty & in_seq).sum())}")
#outside the CSV sequences
print(f"frames outside sequences: {int((~in_seq).sum())}, "
      f"all-zero inside mask: {int((empty & ~in_seq).sum())}")
print("non-zero pixels outside mask, whole day:", int(nz_out.sum()))
print("max value inside mask, whole day:", vmax.max())
bad = np.where(~in_seq & ~empty)[0]
print("frames outside sequences with data (first 20):", bad[:20])