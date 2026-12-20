# Bachelors_Thesis
**Data**
- TAASRAD19 Radar Sequences 2010-2019 HDF5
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
- `avg_cell_value` -> Average of all pixels in the sequence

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
![sample frame](results/sample_frame.png)

### inspect_day.py

- 20180705.hdf5

| id   | start_datetime | end_datetime | run_length | i0 | i1 | n_from_idx |
| ---- | ---------- | ------------------- | --- | - | --- | --- |
| 1343 | 2018-07-05 | 2018-07-05 23:55:00 | 288 | 0 | 287 | 288 | 

- run_length: 24 * 12 = 288 -> no gap
- i0: start frame index (start at 00:00)
- i1: end frame index (end at 23:55)
- n_from_idx: check with run_length (287 - 0 + 1 = 288)
------
- frames in CSV sequences: 288, all-zero inside mask: 0 
- frames outside sequences: 0, all-zero inside mask: 0 
- non-zero pixels outside mask, whole day: 287380 
- max value inside mask, whole day: 52.5 
- frames outside sequences with data (first 20): []
- next -> find a day with gap

### find_gap_day.py

| id   | start_datetime | end_datetime | run_length |
| ---- | ---------- | ------------------- | --- |
| 588 | 2014-08-05 00:00:00 | 2014-08-05 08:45:00 | 106 |
| 589 | 2014-08-05 15:05:00 | 2014-08-05 23:55:00 | 107 |

- find 20140805.hdf5 is zip file on metacentrum
- download it locally and run inspect_day.py on it

### inspect_day.py on 20140805.hdf5 (day with a gap)

- frames in file: 106 | frames in CSV sequences of this day: 213

- frames in CSV sequences: 106, all-zero inside mask: 0
- frames outside sequences: 0, all-zero inside mask: 0
- non-zero pixels outside mask, whole day: 99274
- max value inside mask, whole day: 52.5
- frames outside sequences with data (first 20): []
    
## Terrain data

- grid of 480 x 480 pixels, projected in UTM 32 N coordinate system, with 500 m pixel size covering an area of 
240 km of diameter (27 225 sq km) and centered at the radar site
- The radar is located on Mt. Macaion (1,866m.a.s.l.), within
a complex orographic environment in the center of the Italian Alps (N 46 29′18″, E 11 12′38″)
-  (Franch, G., Maggio, V., Coviello, L. et al. TAASRAD19, a high-resolution weather radar reflectivity dataset for 
precipitation nowcasting. Sci Data 7, 234 (2020). https://doi.org/10.1038/s41597-020-0574-8)


   
- dem source: Copernicus DEM GLO-30, 15 tiles N45-N47 x E009-E013
### ArcGIS PRO
- mosaic To New Raster (32-bit float), then project raster to WGS 84 / UTM 32N (EPSG:32632),
  bilinear resampling, 25 m cells, snapped to the radar grid.
- radar grid: 480 x 480 cells of 500 m, cell edges x 549600-789600, y 5031500-5271500
- 0.5 km: Aggregate, cell factor 20, operator MEAN (ignore NoData), 25 m -> 500 m
- 2 km, 8 km: Aggregate MEAN of the 500 m field (factor 4 and 16), then Resample back to 500 m, bilinear
- edge treatment: all computed on the radar grid + 16 km margin and cropped after

