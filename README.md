# Bachelors_Thesis
**Data**
- Version: 1.0.1
- License: Creative Commons Attribution 4.0 International
- Publisher: Zenodo
- Downloaded on: 13/10/2026
- Files: hdf_archives.zip, hdf_metadata.csv, mask.png
- HDF5, ~34GB

## Done
- git repo
- metacentrum login, clonned repo
- data layout on metacentrum:

  ```
  ~/thesis/
    ├── data/                  <- real files
    └── Bachelors_Thesis/      <- git repo
    ├── data  ->  ~/thesis/data   (symbolic link)
    ├── scripts/
    └── ...
    ```

- hdf_archives.zip downloaded to metacentrum
- hdf_metadata.csv, mask.png downloaded to my pc

### inspect_metadata.py

- 1732 sequences
- columns: `id` `start_datetime` `end_datetime` `run_length` `avg_cell_value` `tags`
- `run_length` -> number of images
- `avg_cell_value` -> 

Mask

- 480x480 pixels
- invalid pixels inside the radar circle

### count_windows.py

- train - 2014-2016
- validation - 2017
- test - 2018-2019
- 720 sequences

| Partition    | Sequence | Images | Windows (12 images)|
| -------- | ------- | -------- | ------- |
| train    | 285     | 69 113   | 65 978  |
| val      | 129     | 24 250   | 22 831  |
| test     | 306     | 61 299   | 57 933  |

### group_events.py

| Gap threshold    | Events | train | val | test |
| -------- | ------- | -------- | ------- | ------- |
| 5min     | 357     | 145      | 72      | 140     |
| 30min    | 251     | 105      | 50      | 96      |
| 60min    | 226     | 103      | 42      | 81      |
| 180min   | 186     | 97       | 33      | 56      |

### inspect_sample.py

- one file -> one day
- doesnt have any timestamp (read from the name of the file??)
- float16
- 0-43,9 (first image)

### inspect_day.py

- mask: 179 333 valid pixels from 230 400, radar circle with radius 240 pixels -> cca 181 000 pixels -> 1 600 pixels inside the circle
- 