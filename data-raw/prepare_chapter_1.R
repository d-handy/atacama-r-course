# Builds the small CSV files for chapter 1 from the public sources.
# Run in the project folder: Rscript data-raw/prepare_chapter_1.R
# Sources:
#   Hoffmeister (2018), CRC1211 Database, DOI 10.5880/CRC1211DB.1 (CC BY-NC-SA 4.0)
#   Matus et al. (2026), DOI 10.5281/zenodo.22647467 (CC BY 4.0)
# The published files were retrieved on 16 December 2026. A later run changes
# the values for 2026, because the stations keep recording.

options(timeout = 600)

get_rain <- function(station, from, to) {
  url <- sprintf(
    "https://www.crc1211db.uni-koeln.de/site/index.php?download=wdata&startdate=%s&enddate=%s&stations=%d",
    from, to, station
  )
  zip <- tempfile(fileext = ".zip")
  folder <- tempfile("crc")
  download.file(url, zip, mode = "wb", quiet = TRUE)
  file <- grep("^station", unzip(zip, list = TRUE)$Name, value = TRUE)
  unzip(zip, files = file, exdir = folder)
  path <- file.path(folder, file)
  on.exit(unlink(c(zip, folder), recursive = TRUE))
  # The portal returns an empty file for periods without any record
  if (file.size(path) == 0) return(data.frame(time = character(), rain_mm = numeric()))
  raw <- read.csv(path, fileEncoding = "latin1", check.names = FALSE)
  data.frame(
    time = as.character(raw[[1]]),
    rain_mm = suppressWarnings(as.numeric(raw[[grep("^Rain_mm", names(raw))]]))
  )
}

# 1) Storm in August 2026, station 31, hourly totals
storm <- get_rain(31, "2026-08-16", "2026-08-19")
storm$date <- substr(storm$time, 1, 10)
storm$hour <- as.integer(substr(storm$time, 12, 13))
storm <- storm[storm$date %in% c("2026-08-16", "2026-08-17", "2026-08-18"), ]
hourly <- aggregate(rain_mm ~ hour + date, storm, sum)
hourly$rain_mm <- round(hourly$rain_mm, 1)
stopifnot(nrow(hourly) == 72)
write.csv(hourly[c("date", "hour", "rain_mm")], "data/storm_hourly.csv",
          row.names = FALSE, quote = FALSE)

# 2) Annual totals, station 32
annual <- do.call(rbind, lapply(2019:2026, function(y) {
  d <- get_rain(32, paste0(y, "-01-01"), paste0(y, "-12-31"))
  d <- d[substr(d$time, 1, 4) == y, ]
  # Number of possible 10-minute values in the full year
  possible <- 144 * as.integer(as.Date(paste0(y + 1, "-01-01")) - as.Date(paste0(y, "-01-01")))
  data.frame(year = y,
             rain_mm = round(sum(d$rain_mm, na.rm = TRUE), 1),
             valid_percent = round(100 * sum(!is.na(d$rain_mm)) / possible))
}))
write.csv(annual, "data/annual_rain.csv", row.names = FALSE, quote = FALSE)

# 2b) Annual totals, station 31, for the figure at the start of the chapter.
#     2024 has no record at all; its total is NA, not 0.
coast <- do.call(rbind, lapply(2019:2025, function(y) {
  d <- get_rain(31, paste0(y, "-01-01"), paste0(y, "-12-31"))
  d <- d[substr(d$time, 1, 4) == y, ]
  possible <- 144 * as.integer(as.Date(paste0(y + 1, "-01-01")) - as.Date(paste0(y, "-01-01")))
  valid <- sum(!is.na(d$rain_mm))
  data.frame(year = y,
             rain_mm = if (valid == 0) NA else round(sum(d$rain_mm, na.rm = TRUE), 1),
             valid_percent = round(100 * valid / possible))
}))
write.csv(coast, "data/annual_rain_coast.csv", row.names = FALSE, quote = FALSE)

# 3) Wettest day of each winter, band LB2 (23.5 to 27 degrees south, includes
#    Taltal and stations 31/32), 1979 to 2019
catalog <- read.csv2(
  url("https://zenodo.org/api/records/22647467/files/ExtremeSeasonalStormEvents_Catalog_2025.csv/content"),
  fileEncoding = "UTF-8-BOM", dec = ".", strip.white = TRUE
)
w <- catalog[catalog$Band == "LB2" & catalog$Season == "JJA", ]
w$year <- as.integer(format(as.Date(w$Date, "%d-%m-%y"), "%Y"))
stopifnot(nrow(w) == 41, !anyDuplicated(w$year))
winters <- data.frame(year = w$year, rain_mm = w$Precipitation)
write.csv(winters[order(winters$year), ], "data/winter_extremes.csv",
          row.names = FALSE, quote = FALSE)
