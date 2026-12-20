# Solution figures for chapter 1, part 3 ("Der Tag als Diagramm", "Der Tag im Verlauf")
# and part 4 ("Wie viel regnet es hier im Jahr?").
# The plots use exactly the solution code shown in the chapter and the default ggplot2
# theme, so students can compare them with their own result.
# Run from the project root: Rscript data-raw/prepare_chapter_1_figures.R

library(readr)
library(dplyr)
library(ggplot2)

storm <- read_csv("data/storm_hourly.csv", show_col_types = FALSE)

storm_17 <- storm |>
  filter(date == "2026-08-17")

storm_17 <- storm_17 |>
  mutate(cum_mm = cumsum(rain_mm))

bars <- ggplot(storm_17, aes(x = hour, y = rain_mm)) +
  geom_col() +
  labs(
    x = "Hour of day",
    y = "Precipitation (mm)",
    title = "Caleta Sur de Punta Grande, 17 August 2026"
  )

line <- ggplot(storm_17, aes(x = hour, y = cum_mm)) +
  geom_line() +
  labs(x = "Hour of day", y = "Cumulative precipitation (mm)")

annual <- read_csv("data/annual_rain.csv", show_col_types = FALSE)

years <- ggplot(annual, aes(x = year, y = rain_mm)) +
  geom_col() +
  labs(x = "Year", y = "Annual precipitation (mm)",
       title = "Quebrada Matancilla, 2019-2026")

ggsave("images/loesung-saeulen-17-august.png", bars, width = 7, height = 4, dpi = 150)
ggsave("images/loesung-kumuliert-17-august.png", line, width = 7, height = 4, dpi = 150)
ggsave("images/loesung-jahressummen-inland.png", years, width = 7, height = 4, dpi = 150)
