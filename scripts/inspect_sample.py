import sys
from pathlib import Path
import h5py
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

path = Path(sys.argv[1])
mask_path = Path("data/raw/mask.png")

# list that will collect (name, dataset) for every dataset found in the file
datasets = []

# callback called by h5py for every group and dataset in the file
def collect(name, obj):
    # keep only datasets (arrays), not groups (folders)
    if isinstance(obj, h5py.Dataset):
        datasets.append((name, obj))

# open the file read-only; the "with" block closes it automatically
with h5py.File(path, "r") as f:
    print("File:", path.name, f"({path.stat().st_size / 1e6:.1f} MB)")
    print("Root attributes:", dict(f.attrs))
    print("Top-level keys (first 10):", list(f.keys())[:10])
    f.visititems(collect)
    print("Number of datasets:", len(datasets))

    # print details of the first 5 and last 5 datasets (to see shape, type and naming)
    for name, ds in datasets[:5] + datasets[-5:]:
        print(f"\n{name}: shape={ds.shape}, dtype={ds.dtype}, "
              f"chunks={ds.chunks}, compression={ds.compression}")
        for k, v in ds.attrs.items():
            print(f"    attr {k} = {v}")

    # find the first dataset that looks like an image (2 or more dimensions)
    first = next(((n, d) for n, d in datasets if d.ndim >= 2), None)
    if first is None:
        sys.exit("No 2D+ dataset found.")
    # unpack its name and the dataset object
    name, ds = first
    arr = ds[...]
    # ff it is a stack of frames (3D), take the first frame only
    frame = arr[0] if arr.ndim == 3 else arr

    print(f"\nPlotting dataset '{name}', frame shape {frame.shape}")
    print("min / max:", np.nanmin(frame), np.nanmax(frame))
    print("NaN count:", int(np.isnan(frame.astype(float)).sum()))
    vals, counts = np.unique(frame, return_counts=True)
    top = np.argsort(counts)[::-1][:5]
    print("Most common values:", list(zip(vals[top], counts[top])))

# load the mask as an array (1 = valid pixel, 0 = invalid, to be confirmed on the data)
mask = np.array(Image.open(mask_path))
if mask.shape != frame.shape:
    print("WARNING: mask shape", mask.shape, "!= frame shape", frame.shape)

# create three side-by-side panels
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
# panel 1: the raw frame
im0 = axes[0].imshow(frame)
axes[0].set_title("raw frame")
plt.colorbar(im0, ax=axes[0])
# panel 2: the mask
im1 = axes[1].imshow(mask)
axes[1].set_title("mask.png")
plt.colorbar(im1, ax=axes[1])
# panel 3: frame with pixels outside the mask hidden (set to NaN)
if mask.shape == frame.shape:
    masked = np.where(mask == 1, frame.astype(float), np.nan)
    im2 = axes[2].imshow(masked)
    axes[2].set_title("frame where mask == 1")
    plt.colorbar(im2, ax=axes[2])

plt.savefig("results/sample_frame.png", dpi=120, bbox_inches="tight")
plt.show()