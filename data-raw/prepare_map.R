# Builds data/countries.geojson, the country outlines for the map on the start page.
# Run in the project folder: Rscript data-raw/prepare_map.R
# Source: Natural Earth, Admin 0 - Countries, 1:50m, release v5.1.2 (public domain).
#   https://www.naturalearthdata.com/

library(jsonlite)

url <- paste0(
  "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/",
  "v5.1.2/geojson/ne_50m_admin_0_countries.geojson"
)
world <- fromJSON(url, simplifyVector = FALSE)

keep <- c("Chile", "Peru", "Bolivia", "Argentina")
features <- Filter(function(f) f$properties$NAME %in% keep, world$features)
stopifnot(length(features) == length(keep))

round_coords <- function(x) {
  if (is.list(x)) lapply(x, round_coords) else round(x, 3)
}

features <- lapply(features, function(f) {
  list(
    type = "Feature",
    properties = list(name = f$properties$NAME, name_de = f$properties$NAME_DE),
    geometry = list(
      type = f$geometry$type,
      coordinates = round_coords(f$geometry$coordinates)
    )
  )
})

write_json(
  list(type = "FeatureCollection", features = features),
  "data/countries.geojson",
  auto_unbox = TRUE, digits = NA
)
