from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image

RAW = Path("../data/raw")

df = pd.read_csv(RAW / "hdf_metadata.csv")
print("table shape:", df.shape)
print(df.dtypes)
print("\n10 rows:")
print(df.head(10).to_string())
print("\nstatistics:")
print(df.describe(include="all").T.to_string())

#mask
img = Image.open(RAW / "mask.png")
print("\nmask: mode =", img.mode, ", size =", img.size)
mask = np.array(img)
print("shape:", mask.shape, ", dtype:", mask.dtype)
print("unique:", np.unique(mask)[:20])

plt.figure(figsize=(6, 6))
plt.imshow(mask)
plt.title("mask.png")
plt.colorbar()
plt.savefig("../data/results/mask_preview.png", dpi=120, bbox_inches="tight")
plt.show()