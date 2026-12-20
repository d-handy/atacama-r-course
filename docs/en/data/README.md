# Data

The files in this folder are derived from three public data sets. Neither source file is redistributed unchanged. Each entry below names the source, its licence and the changes made.

The station data and the event catalogue were retrieved on 16 December 2026, the map data on 20 December 2026.

## Weather station data

**Source:** Hoffmeister, D. (2018). Meteorological and soil measurements of the permanent weather stations in the Atacama desert, Chile. CRC1211 Database (CRC1211DB). [doi:10.5880/CRC1211DB.1](https://doi.org/10.5880/CRC1211DB.1)

**Licence:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The three derived files below are shared under the same licence.

### `storm_hourly.csv`

Hourly rainfall at station 31 from 16 to 18 August 2026 (72 rows).

| Column | Content |
|---|---|
| `date` | Date (YYYY-MM-DD), as recorded by the station |
| `hour` | Hour of the day, 0 to 23 |
| `rain_mm` | Rainfall in the hour, in mm |

Changes: the 10-minute rainfall values were summed per hour and rounded to 0.1 mm. All other variables were dropped.

### `annual_rain.csv`

Annual rainfall at station 32 from 2019 to 2026 (8 rows). The value for 2026 covers the year up to the retrieval date.

| Column | Content |
|---|---|
| `year` | Calendar year |
| `rain_mm` | Rainfall total of the year, in mm |
| `valid_percent` | Share of the year's possible 10-minute values that are present, in percent |

Changes: the 10-minute rainfall values were summed per calendar year, ignoring missing values, and rounded to 0.1 mm. `valid_percent` was added. All other variables were dropped.

### `annual_rain_coast.csv`

Annual rainfall at station 31 from 2019 to 2025 (7 rows), for the figure at the start of chapter 1. Columns as in `annual_rain.csv`. The station has no record for 2024; there `rain_mm` is `NA` and `valid_percent` is 0. The record starts on 28 February 2019.

Changes: as for `annual_rain.csv`. Retrieved on 20 December 2026.

## Event catalogue

**Source:** Matus, F., Paredes-Aravena, M., Garces, A., Pinto, D., Lagos-Zúñiga, M. A. and Montserrat, S. (2026). Comprehensive Catalog of Extreme Precipitation Events in Northern-Central Chile (17.5°S–30°S). Zenodo. [doi:10.5281/zenodo.22647467](https://doi.org/10.5281/zenodo.22647467), file `ExtremeSeasonalStormEvents_Catalog_2025.csv`

**Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

### `winter_extremes.csv`

One catalogue event per austral winter (June to August) from 1979 to 2019 for latitude band LB2, 23.5°S to 27°S (41 rows).

| Column | Content |
|---|---|
| `year` | Year of the event |
| `rain_mm` | Precipitation of the event, in mm, as given in the catalogue |

Changes: the catalogue was filtered to band LB2 and season JJA. The year was extracted from the event date, and the precipitation column was renamed. All other columns were dropped.

## Map

**Source:** Natural Earth, Admin 0 – Countries, scale 1:50m, release v5.1.2. [naturalearthdata.com](https://www.naturalearthdata.com/)

**Licence:** public domain

### `countries.geojson`

Outlines of Chile, Peru, Bolivia and Argentina for the map on the course start page.

Changes: all other countries were dropped, only the English and German country names were kept as attributes, and coordinates were rounded to three decimal places. The script `data-raw/prepare_map.R` builds the file.
