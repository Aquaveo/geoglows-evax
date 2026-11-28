"""Build the global flood-event reference list for 2021-10-26 .. 2026-10-26.

Sources, in order of precedence for each field:
  * GDACS / GloFAS event list (dates, centroid lat/lon, alert level) -- queried
    from https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH
  * English Wikipedia event articles (impacts, cause) -- infoboxes and leads
  * Contemporaneous news reporting for events where the two disagree

Emits a CSV and a Markdown table. Run:  python3 scripts/build_flood_events.py
"""

import csv
import json
import sys
from datetime import date, timedelta
from math import cos, hypot, radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_flood_type import classify  # noqa: E402

# flood_type vocabulary -- the dominant generating mechanism, not the weather:
#   riverine      main-stem / large-basin channel overtopping
#   flash         rapid small-catchment response (cloudburst, convective cell)
#   pluvial-urban rainfall exceeding drainage capacity, little channel routing
#   coastal       storm surge, king tide, wave setup
#   dam-failure   dam, levee, dyke or embankment breach (incl. deliberate)
#   glof          glacial-lake outburst, ice/rock collapse, landslide-dam burst
#   snowmelt      freshet, rain-on-snow
#   compound      two or more of the above at comparable magnitude

COLUMNS = [
    "start", "end", "event", "countries", "iso3", "region_or_basin",
    "flood_type", "flood_type_inferred", "cause", "deaths",
    "displaced_or_affected", "gdacs_alert", "lat", "lon", "coord_source",
    "source", "rfs_river_ids", "rfs_pick_basis", "rfs_dist_km",
    "rfs_drainage_km2", "date_precision",
]

# RFS reaches to verify against, from scripts/match_river_reaches.py.
# rfs_river_ids holds up to three candidates, best first; the first is the pick.
# rfs_pick_basis says how much it is worth, and the three are not equivalent:
#   channel-point    a hand-placed point on the channel that flooded, then the
#                    local main stem. The strongest, and the only one that
#                    reliably finds the right river on a large basin.
#   at-location      the event's own point, then the main stem within 10-20 km.
#                    Good where the point is good.
#   largest-in-area  no point to stand on, so the biggest river in the region.
#                    A proxy, not the reach that flooded. Filter these out for
#                    anything that needs to be right.
# rfs_dist_km is how far the pick sits from the point it was searched around.

# flood_type is evidence: a curated reading of the event, or NOAA's own
# EVENT_TYPE/FLOOD_CAUSE fields. flood_type_inferred is a GUESS, keyword-matched
# from IFRC GO prose by scripts/classify_flood_type.py, and it is kept in its
# own column so it can never be mistaken for the former. Measured against the
# IFRC records that restate a curated event, it agreed about half the time on a
# sample of 25 -- too weak and too small to merge into flood_type. Treat it as a
# lead to check, not a classification, and exclude it from any analysis.

# date_precision is derived from the dates themselves, by date_precision()
# below. It exists because window length means two unrelated things at once: a
# real hydrograph on a big basin, and a season nobody pinned to dates. Do not
# read a long window as a long flood without checking this column first.

# coord_source tells you how far to trust lat/lon:
#   gdacs   GloFAS event centroid, as the alerting system computed it
#   place   hand-placed on a named town or site, roughly +/-25 km
#   area    hand-placed on a province, region or river reach, +/-150 km
#   basin   hand-placed on a large or multi-country basin, +/-400 km
#   country country centroid only, because the source records no finer location
# Only 'gdacs' is defensible as an event centroid. 'country' is not a location
# in any useful sense for a river-reach check -- it says which country, nothing
# more -- and every IFRC-sourced row carries it.
#
# source says where the row came from:
#   curated  GDACS/GloFAS plus Wikipedia, classified and placed by hand
#   ifrc     IFRC GO operations register, bulk-imported

ISO3 = {
    "Afghanistan": "AFG", "Albania": "ALB", "Angola": "AGO", "Argentina": "ARG",
    "Armenia": "ARM", "Australia": "AUS", "Austria": "AUT", "Bangladesh": "BGD",
    "Bolivia": "BOL", "Bosnia and Herzegovina": "BIH", "Botswana": "BWA",
    "Brazil": "BRA", "Burundi": "BDI", "Cameroon": "CMR", "Canada": "CAN",
    "Chad": "TCD", "China": "CHN", "Croatia": "HRV", "Cuba": "CUB",
    "Czechia": "CZE", "DR Congo": "COD", "Denmark": "DNK",
    "Dominican Rep.": "DOM", "Ethiopia": "ETH", "France": "FRA",
    "Georgia": "GEO", "Germany": "DEU", "Ghana": "GHA", "Greece": "GRC",
    "Haiti": "HTI", "Hong Kong": "HKG", "India": "IND", "Indonesia": "IDN",
    "Iran": "IRN", "Italy": "ITA", "Jamaica": "JAM", "Japan": "JPN",
    "Jordan": "JOR", "Kazakhstan": "KAZ", "Kenya": "KEN", "Libya": "LBY",
    "Madagascar": "MDG", "Malawi": "MWI", "Malaysia": "MYS", "Mali": "MLI",
    "Mexico": "MEX", "Mongolia": "MNG", "Mozambique": "MOZ", "Myanmar": "MMR",
    "Nepal": "NPL", "Netherlands": "NLD", "New Zealand": "NZL", "Niger": "NER",
    "Nigeria": "NGA", "Oman": "OMN", "Pakistan": "PAK",
    "Papua New Guinea": "PNG", "Philippines": "PHL", "Poland": "POL",
    "Puerto Rico": "PRI", "Romania": "ROU", "Russia": "RUS", "Rwanda": "RWA",
    "Samoa": "WSM", "Saudi Arabia": "SAU", "Slovakia": "SVK", "Slovenia": "SVN",
    "Somalia": "SOM", "South Africa": "ZAF", "South Korea": "KOR",
    "South Sudan": "SSD", "Spain": "ESP", "Sri Lanka": "LKA", "Sudan": "SDN",
    "Suriname": "SUR", "Switzerland": "CHE", "Taiwan": "TWN", "Tanzania": "TZA",
    "Thailand": "THA", "UAE": "ARE", "Uganda": "UGA", "Ukraine": "UKR",
    "United Kingdom": "GBR", "United States": "USA", "Uruguay": "URY",
    "Vietnam": "VNM", "Yemen": "YEM", "Zimbabwe": "ZWE",
}

# Coarse country bounding boxes by ISO3 (lat_min, lat_max, lon_min, lon_max),
# generous at the edges. These exist to catch sign flips and transposed lat/lon
# in the hand-placed coordinates, not to validate precision.
BBOX = {
    "AFG": (29.3, 38.6, 60.5, 74.9), "ALB": (39.6, 42.7, 19.2, 21.1),
    "AGO": (-18.1, -4.3, 11.6, 24.1), "ARG": (-55.1, -21.7, -73.6, -53.6),
    "ARM": (38.8, 41.4, 43.4, 46.7), "AUS": (-44.0, -9.1, 112.9, 154.0),
    "AUT": (46.3, 49.1, 9.5, 17.2), "BGD": (20.5, 26.7, 88.0, 92.7),
    "BOL": (-23.0, -9.6, -69.7, -57.4), "BIH": (42.5, 45.3, 15.7, 19.7),
    "BWA": (-26.9, -17.7, 19.9, 29.4), "BRA": (-34.0, 5.3, -74.0, -34.7),
    "BDI": (-4.5, -2.3, 28.9, 30.9), "CMR": (1.6, 13.1, 8.4, 16.2),
    "CAN": (41.6, 83.2, -141.1, -52.5), "TCD": (7.4, 23.5, 13.4, 24.1),
    "CHN": (17.9, 53.6, 73.4, 135.1), "HRV": (42.3, 46.6, 13.4, 19.5),
    "CUB": (19.8, 23.3, -85.0, -74.1), "CZE": (48.5, 51.1, 12.0, 18.9),
    "COD": (-13.5, 5.4, 12.1, 31.4), "DNK": (54.5, 57.8, 8.0, 15.2),
    "DOM": (17.5, 20.0, -72.1, -68.3), "ETH": (3.4, 15.0, 32.9, 48.0),
    "FRA": (41.3, 51.1, -5.2, 9.6), "GEO": (41.0, 43.6, 39.9, 46.7),
    "DEU": (47.2, 55.1, 5.8, 15.1), "GHA": (4.7, 11.2, -3.3, 1.2),
    "GRC": (34.8, 41.8, 19.3, 28.3), "HTI": (18.0, 20.1, -74.5, -71.6),
    "HKG": (22.1, 22.6, 113.8, 114.5), "IND": (6.7, 35.6, 68.1, 97.5),
    "IDN": (-11.1, 6.1, 94.9, 141.1), "IRN": (25.0, 39.8, 44.0, 63.4),
    "ITA": (35.4, 47.1, 6.6, 18.6), "JAM": (17.6, 18.6, -78.4, -76.1),
    "JPN": (24.0, 45.6, 122.9, 146.0), "JOR": (29.1, 33.4, 34.9, 39.3),
    "KAZ": (40.5, 55.5, 46.4, 87.4), "KEN": (-4.8, 5.1, 33.9, 41.9),
    "LBY": (19.5, 33.2, 9.3, 25.2), "MDG": (-25.7, -11.9, 43.2, 50.5),
    "MWI": (-17.2, -9.3, 32.6, 36.0), "MYS": (0.8, 7.4, 99.6, 119.3),
    "MLI": (10.1, 25.0, -12.3, 4.3), "MEX": (14.5, 32.8, -118.5, -86.7),
    "MNG": (41.5, 52.2, 87.7, 119.9), "MOZ": (-26.9, -10.4, 30.2, 40.9),
    "MMR": (9.4, 28.6, 92.1, 101.2), "NPL": (26.3, 30.5, 80.0, 88.3),
    "NLD": (50.7, 53.7, 3.3, 7.3), "NZL": (-47.4, -34.3, 166.4, 178.6),
    "NER": (11.6, 23.6, 0.1, 16.0), "NGA": (4.2, 13.9, 2.6, 14.7),
    "OMN": (16.6, 26.5, 52.0, 59.9), "PAK": (23.6, 37.1, 60.8, 77.9),
    "PNG": (-11.7, -1.3, 140.8, 155.9), "PHL": (4.5, 21.2, 116.9, 126.6),
    "POL": (49.0, 54.9, 14.1, 24.2), "PRI": (17.8, 18.6, -67.3, -65.2),
    "ROU": (43.6, 48.3, 20.2, 29.8), "RUS": (41.1, 81.9, 19.6, 180.0),
    "RWA": (-2.9, -1.0, 28.8, 30.9), "WSM": (-14.1, -13.4, -172.8, -171.4),
    "SAU": (16.3, 32.2, 34.5, 55.7), "SVK": (47.7, 49.6, 16.8, 22.6),
    "SVN": (45.4, 46.9, 13.3, 16.7), "SOM": (-1.7, 12.0, 40.9, 51.5),
    "ZAF": (-35.0, -22.1, 16.4, 33.0), "KOR": (33.1, 38.7, 125.9, 129.6),
    "SSD": (3.4, 12.3, 24.1, 35.9), "ESP": (35.9, 43.9, -9.4, 4.4),
    "LKA": (5.9, 9.9, 79.6, 81.9), "SDN": (8.6, 22.3, 21.8, 38.6),
    "SUR": (1.8, 6.1, -58.1, -53.9), "CHE": (45.8, 47.9, 5.9, 10.6),
    "TWN": (21.9, 25.4, 119.5, 122.1), "TZA": (-11.8, -0.9, 29.3, 40.5),
    "THA": (5.6, 20.5, 97.3, 105.7), "ARE": (22.6, 26.1, 51.5, 56.4),
    "UGA": (-1.5, 4.3, 29.5, 35.1), "UKR": (44.3, 52.4, 22.1, 40.3),
    "GBR": (49.8, 60.9, -8.7, 1.8), "USA": (18.9, 71.4, -179.2, -66.9),
    "URY": (-35.0, -30.0, -58.5, -53.1), "VNM": (8.2, 23.4, 102.1, 109.5),
    "YEM": (12.1, 19.0, 42.5, 54.6), "ZWE": (-22.5, -15.6, 25.2, 33.1),
    # countries that arrive only with the IFRC GO import
    "AZE": (38.4, 41.9, 44.8, 50.4), "BEN": (6.2, 12.4, 0.8, 3.9),
    "BFA": (9.4, 15.1, -5.6, 2.4), "BGR": (41.2, 44.3, 22.3, 28.7),
    "BLR": (51.2, 56.2, 23.1, 32.8), "BLZ": (15.8, 18.5, -89.3, -87.4),
    "CAF": (2.2, 11.1, 14.4, 27.5), "CHL": (-56.0, -17.4, -75.8, -66.4),
    "CIV": (4.3, 10.8, -8.7, -2.4), "COG": (-5.1, 3.8, 11.1, 18.7),
    "COL": (-4.3, 13.5, -79.1, -66.8), "CPV": (14.7, 17.3, -25.4, -22.6),
    "CRI": (8.0, 11.3, -86.0, -82.5), "DJI": (10.9, 12.8, 41.7, 43.5),
    "DZA": (18.9, 37.2, -8.7, 12.1), "ECU": (-5.1, 1.5, -92.1, -75.2),
    "EGY": (21.9, 31.8, 24.6, 36.9), "FJI": (-21.0, -12.4, 176.8, 180.0),
    "GAB": (-4.0, 2.4, 8.6, 14.6), "GIN": (7.1, 12.7, -15.1, -7.6),
    "GMB": (13.0, 13.9, -17.0, -13.7), "GNB": (10.8, 12.7, -16.8, -13.6),
    "GNQ": (-1.5, 3.8, 5.6, 11.4), "GRD": (11.9, 12.4, -61.9, -61.3),
    "GTM": (13.7, 17.9, -92.3, -88.2), "GUY": (1.1, 8.6, -61.4, -56.4),
    "HND": (12.9, 16.6, -89.4, -83.1), "IRQ": (29.0, 37.4, 38.7, 48.6),
    "KGZ": (39.1, 43.3, 69.2, 80.3), "KHM": (10.4, 14.7, 102.3, 107.7),
    "LAO": (13.9, 22.6, 100.0, 107.7), "LBR": (4.3, 8.6, -11.5, -7.3),
    "MAR": (27.6, 36.0, -13.2, -0.9), "MDA": (45.4, 48.5, 26.6, 30.2),
    "MKD": (40.8, 42.4, 20.4, 23.1), "MRT": (14.7, 27.3, -17.1, -4.8),
    "NOR": (57.9, 71.2, 4.6, 31.1), "PAN": (7.2, 9.7, -83.1, -77.1),
    "PER": (-18.4, 0.1, -81.4, -68.6), "PRY": (-27.6, -19.3, -62.7, -54.2),
    "SEN": (12.3, 16.7, -17.6, -11.3), "SLE": (6.9, 10.1, -13.4, -10.2),
    "SLV": (13.1, 14.5, -90.2, -87.6), "SRB": (42.2, 46.2, 18.8, 23.1),
    "STP": (0.0, 1.8, 6.4, 7.5), "SYR": (32.3, 37.4, 35.6, 42.4),
    "TGO": (6.0, 11.2, -0.2, 1.9), "TJK": (36.6, 41.1, 67.3, 75.2),
    "TLS": (-9.6, -8.1, 124.0, 127.4), "TTO": (10.0, 11.4, -62.0, -60.4),
    "TUN": (30.2, 37.6, 7.5, 11.7), "TUR": (35.8, 42.2, 25.6, 44.9),
    "VEN": (0.6, 12.3, -73.4, -59.7), "ZMB": (-18.1, -8.2, 21.9, 33.8),
}

# Countries wide enough that "same country, nearby date" is not evidence of the
# same flood. For these the dedup window is tightened to no padding at all.
LARGE = {
    "RUS", "CAN", "USA", "CHN", "BRA", "AUS", "IND", "ARG", "KAZ", "DZA",
    "COD", "SAU", "MEX", "IDN", "LBY", "IRN", "MNG", "PER", "TCD", "NER",
    "AGO", "MLI", "ZAF", "COL", "ETH", "BOL", "MRT", "EGY", "TZA", "NGA",
    "VEN", "PAK", "TUR", "CHL", "ZMB", "MMR", "SSD", "SOM", "MOZ", "KEN",
}

# fmt: off
ROWS = [
    # ---- late 2021 ------------------------------------------------------
    ("2021-11-01", "2021-11-30", "2021 South India floods", "India; Sri Lanka", "Tamil Nadu, Andhra Pradesh", "pluvial-urban", "Depression BOB 05 and NE monsoon low", "41", "", "Orange", 15.92, 80.19),
    ("2021-11-04", "2021-11-11", "2021 Bosnia and Herzegovina floods", "Bosnia and Herzegovina", "nationwide", "flash", "Heavy rainfall", "0", "", "", None, None),
    ("2021-11-13", "2021-11-16", "2021 Pacific Northwest floods", "Canada; United States", "Fraser Valley, Sumas Prairie; Washington", "riverine", "Pineapple Express atmospheric river", "5", "", "", None, None),
    ("2021-12-16", "2022-01-10", "2021-2022 Malaysian floods", "Malaysia", "Peninsular Malaysia, 8 states", "riverine", "Tropical Depression 29W landfall", "54", "71,000 displaced", "Orange", 4.81, 100.98),
    ("2021-12-24", "2022-01-05", "Late December 2021 Bahia floods", "Brazil", "Bahia", "riverine", "Record rainfall", "21", "62,800 displaced", "", None, None),
    ("2021-12-28", "2022-01-10", "Cyclone Seth flooding", "Australia", "SE Queensland", "flash", "Degenerated tropical cyclone remnant low", "5", "", "", None, None),

    # ---- 2022 -----------------------------------------------------------
    ("2022-01-10", "2022-01-20", "2022 Eastern Cape floods", "South Africa", "Mdantsane, Eastern Cape", "flash", "Thunderstorm on a floodplain township", "20", "", "", None, None),
    ("2022-01-17", "2022-01-18", "2022 Montevideo flood", "Uruguay", "Montevideo, Canelones", "pluvial-urban", "Extreme short-duration rainfall", "0", "", "", None, None),
    ("2022-01-18", "2022-02-09", "2022 Antananarivo floods", "Madagascar", "Antananarivo", "pluvial-urban", "Tropical Storm Ana; 226 mm overnight", "34", "", "Orange", -18.80, 47.23),
    ("2022-01-31", "2022-02-01", "2022 Haiti floods", "Haiti", "Cap-Haitien, north", "flash", "Heavy rains", "10", "2,500 families displaced", "", None, None),
    ("2022-02-15", "2022-02-16", "2022 Petropolis floods", "Brazil", "Petropolis, Rio de Janeiro", "flash", "258 mm in 3 h on steep urban slopes", "231", "", "", None, None),
    ("2022-02-25", "2022-03-05", "2022 Malaysian east coast floods", "Malaysia", "Kelantan, Terengganu", "riverine", "Continuous monsoon rainfall", "", "9,000+ displaced", "", None, None),
    ("2022-02-26", "2022-03-10", "Destruction of the Kozarovychi Dam", "Ukraine", "Irpin River, Kyiv Oblast", "dam-failure", "Deliberate breach to halt an advance", "", "2,800 ha inundated", "", None, None),
    ("2022-02-22", "2022-05-10", "2022 eastern Australia floods", "Australia", "SE Queensland, NSW (Brisbane, Lismore)", "riverine", "La Nina record rainfall on saturated ground", "27", "", "", None, None),
    ("2022-03-01", "2022-03-31", "2022 Suriname floods", "Suriname", "eastern interior", "riverine", "La Nina suppressed the short dry season", "", "", "", None, None),
    ("2022-04-03", "2022-04-11", "April 2022 Philippines floods (TS Megi)", "Philippines", "Mindanao, Visayas", "compound", "Tropical Storm Megi/Agaton rainfall", "", "", "Orange", 8.40, 124.71),
    ("2022-04-08", "2022-04-18", "2022 KwaZulu-Natal floods", "South Africa", "Durban, eThekwini", "flash", "Cut-off low; 300+ mm in 24 h", "436", "40,000+ displaced", "Orange", -29.86, 31.01),
    ("2022-04-01", "2022-04-30", "2022 Bukavu floods", "DR Congo", "Bukavu, South Kivu", "flash", "Heavy rain on deforested slopes", "16", "", "", None, None),
    ("2022-05-20", "2022-05-30", "2022 Northeastern Brazil floods", "Brazil", "Pernambuco (Recife), Alagoas", "flash", "Easterly wave disturbances; hillside slides", "109", "", "Orange", -7.08, -36.06),
    ("2022-05-01", "2022-08-31", "2022 Afghanistan floods", "Afghanistan", "Parwan, Logar, Khost", "flash", "Seasonal downpours on bare catchments", "670", "", "", None, None),
    ("2022-05-26", "2022-06-14", "2022 China southern floods", "China", "Guangdong, Jiangxi (Pearl, Bei)", "riverine", "Prolonged meiyu front rainfall", "", "", "Orange", 23.75, 114.70),
    ("2022-05-15", "2022-06-30", "2022 India-Bangladesh floods (Sylhet)", "India; Bangladesh", "Assam, Meghalaya, Sylhet (Barak, Surma)", "riverine", "Record pre-monsoon rain over Cherrapunji", "197", "9,000,000 affected", "", None, None),
    ("2022-06-19", "2022-07-10", "2022 Silchar floods", "India", "Silchar, Assam (Barak River)", "dam-failure", "Dyke breach at Bethkundi", "200+", "5,400,000 affected", "", None, None),
    ("2022-06-10", "2022-06-20", "2022 Montana floods", "United States", "Yellowstone River, Yellowstone NP", "snowmelt", "Rain-on-snow freshet", "1", "", "", None, None),
    ("2022-06-15", "2022-10-31", "2022 Pakistan floods", "Pakistan", "Sindh, Balochistan, Indus basin", "compound", "Record monsoon + glacier melt after heatwave", "1,739", "33,000,000 affected; USD 40bn", "Red", 36.00, 75.00),
    ("2022-07-08", "2022-07-09", "2022 Amarnath floods", "India", "Amarnath, Jammu and Kashmir", "flash", "Cloudburst over a pilgrimage camp", "16", "40+ missing", "", None, None),
    ("2022-07-01", "2022-07-15", "2022 New South Wales floods", "Australia", "Hawkesbury-Nepean, Sydney", "riverine", "East coast low on saturated catchments", "1", "85,000 displaced", "", None, None),
    ("2022-07-22", "2022-08-05", "2022 Iranian floods", "Iran", "Mazandaran, Yazd, Fars (21 provinces)", "flash", "Historic convective rainfall on arid terrain", "95", "200+ missing", "", None, None),
    ("2022-07-26", "2022-07-29", "2022 United Arab Emirates floods", "UAE", "Fujairah, Kalba, Ras Al Khaimah", "flash", "Heaviest rainfall in decades", "7", "", "", None, None),
    ("2022-07-24", "2022-08-01", "July-August 2022 United States floods", "United States", "St. Louis, E. Kentucky, Las Vegas", "flash", "Repeated training thunderstorms", "38", "", "", None, None),
    ("2022-07-26", "2022-08-01", "2022 Appalachian floods", "United States", "E. Kentucky, SW Virginia, S. West Virginia", "flash", "Training storms over steep hollows", "45", "", "", None, None),
    ("2022-08-01", "2022-11-08", "2022 Ethiopia floods", "Ethiopia", "Gambela, Baro-Akobo", "riverine", "Prolonged seasonal rainfall", "", "", "Orange", 8.25, 34.59),
    ("2022-08-03", "2022-08-15", "August 2022 Japan floods", "Japan", "Tohoku, Hokuriku", "riverine", "Stationary front record rainfall", "", "", "Orange", 34.93, 138.10),
    ("2022-08-11", "2022-08-28", "2022 Uttar Pradesh monsoon floods", "India", "Ganga plain, Uttar Pradesh", "riverine", "Monsoon surge", "", "", "Orange", 27.13, 80.86),
    ("2022-08-17", "2022-08-20", "2022 Qinghai floods", "China", "Datong County, Qinghai", "flash", "Rainstorm-triggered landslide diverted a river", "16", "36 missing", "", None, None),
    ("2022-08-08", "2022-08-09", "2022 South Korea floods", "South Korea", "Seoul, Gangnam", "pluvial-urban", "Heaviest rainfall in 80 years", "9", "", "", None, None),
    ("2022-08-23", "2022-08-28", "Tropical Storm Ma-on (Florita)", "Philippines", "Luzon", "compound", "Tropical storm rainfall", "7", "", "", None, None),
    ("2022-09-06", "2022-09-07", "2022 Kasese District landslides", "Uganda", "Kasese, Rwenzori foothills", "flash", "Heavy rainfall, debris flow", "15", "", "", None, None),
    ("2022-07-01", "2022-09-30", "2022 Chad floods", "Chad", "N'Djamena, Chari-Logone", "riverine", "Heaviest rains since 1990", "22", "442,000 affected", "", None, None),
    ("2022-06-01", "2022-10-31", "2022 Sudan floods", "Sudan", "Blue and White Nile", "riverine", "Seasonal Nile flood", "", "314,500 affected", "", None, None),
    ("2022-08-27", "2022-09-03", "2022 Niger State floods", "Nigeria", "Niger River, central Nigeria", "riverine", "Seasonal rainfall", "", "", "Orange", 8.73, 5.76),
    ("2022-09-10", "2022-11-15", "2022 Nigeria floods", "Nigeria", "Niger-Benue confluence, Bayelsa, Anambra", "compound", "Record rains plus Lagdo Dam release (Cameroon)", "612", "1,400,000 displaced", "Red", 4.76, 6.03),
    ("2022-09-01", "2022-09-30", "2022 Adamawa State flood", "Nigeria", "Adamawa, Benue River", "compound", "Heavy rain, river overflow, dam spill", "25", "6,600,000 exposed", "", None, None),
    ("2022-09-15", "2022-09-16", "2022 Marche flood", "Italy", "Senigallia, Misa River", "flash", "Self-regenerating storm, 420 mm in 8 h", "12", "", "", None, None),
    ("2022-09-14", "2022-09-16", "Typhoon Muifa flooding", "China; Taiwan", "Shanghai, Zhejiang", "compound", "Typhoon Muifa landfall rainfall and surge", "", "", "Red", 31.23, 121.47),
    ("2022-09-16", "2022-09-24", "Hurricane Fiona", "Puerto Rico; Dominican Rep.; Canada", "Puerto Rico; Atlantic Canada", "compound", "Tropical cyclone rainfall and surge", "29", "USD 3bn", "", None, None),
    ("2022-09-26", "2022-10-05", "Hurricane Ian", "United States; Cuba", "SW Florida, Fort Myers", "coastal", "Category 4 storm surge plus inland rainfall", "161", "USD 112bn", "", None, None),
    ("2022-10-15", "2022-10-20", "2022 Balrampur floods", "India", "Balrampur, Uttar Pradesh (Rapti)", "riverine", "Late heavy rainfall", "", "1,300 villages affected", "", None, None),
    ("2022-10-15", "2022-10-16", "2022 Greek floods", "Greece", "Crete", "flash", "Thunderstorm, 150 mm in under 12 h", "2", "", "", None, None),
    ("2022-10-17", "2022-10-29", "Tropical Storm Nalgae (Paeng)", "Philippines", "Maguindanao, Bicol", "compound", "Tropical storm rainfall, debris flows", "", "", "Orange", 12.75, 122.73),
    ("2022-10-24", "2022-10-29", "Cyclone Sitrang flooding", "Bangladesh", "Barisal, Dhaka divisions", "compound", "Cyclone rainfall and surge", "", "", "Orange", 24.48, 90.29),
    ("2022-10-01", "2022-12-15", "2022 south eastern Australia floods", "Australia", "Victoria, NSW, Tasmania (Murray, Goulburn)", "riverine", "La Nina and negative IOD; repeated peaks", "7", "", "", None, None),
    ("2022-12-10", "2023-01-23", "2022-2023 Philippine floods", "Philippines", "Mindanao, Misamis Occidental/Oriental", "riverine", "Shear line and northeast monsoon", "97", "25 missing", "Orange", 11.33, 125.00),
    ("2022-12-12", "2022-12-15", "2022 Kinshasa floods", "DR Congo", "Kinshasa", "pluvial-urban", "Heavy rain on unplanned settlements", "169", "", "Orange", -5.80, 13.49),
    ("2022-11-24", "2022-12-24", "2022-2023 Saudi Arabia floods", "Saudi Arabia", "Jeddah, Mecca", "flash", "Torrential rain on hard arid surfaces", "2", "", "", None, None),
    ("2022-12-27", "2022-12-28", "2022 Jordan floods", "Jordan", "Petra", "flash", "Historic rainstorm in a slot canyon", "", "1,700 evacuated", "", None, None),
    ("2022-12-31", "2023-03-25", "2022-2023 California floods", "United States", "Central Coast, Sacramento, Pajaro", "compound", "Nine atmospheric rivers, levee breaches", "22+", "", "", None, None),

    # ---- 2023 -----------------------------------------------------------
    ("2023-01-27", "2023-02-01", "2023 Auckland Anniversary floods", "New Zealand", "Auckland, upper North Island", "pluvial-urban", "Atmospheric river; wettest day on record", "4", "", "", None, None),
    ("2023-02-12", "2023-02-16", "Cyclone Gabrielle", "New Zealand", "Hawke's Bay, Gisborne (Esk, Tutaekuri)", "riverine", "Ex-tropical cyclone on saturated catchments", "11", "NZD 14bn", "", None, None),
    ("2023-02-18", "2023-02-20", "2023 Sao Paulo floods and landslides", "Brazil", "Sao Sebastiao, Sao Paulo coast", "flash", "682 mm in 24 h, record for Brazil", "65", "58 missing", "", None, None),
    ("2023-02-21", "2023-03-15", "Cyclone Freddy", "Malawi; Mozambique; Madagascar", "Shire River, Blantyre", "compound", "Longest-lived tropical cyclone on record", "1,434", "2,300,000 affected", "Orange", -15.31, 35.33),
    ("2023-03-20", "2023-04-14", "2023 Somalia floods (Gu rains)", "Somalia", "Shabelle and Juba rivers", "riverine", "Gu season rains after prolonged drought", "", "460,000 displaced", "Orange", 2.34, 42.28),
    ("2023-04-01", "2023-04-15", "2023 Tanganyika floods", "DR Congo", "Lake Tanganyika basin", "riverine", "Record lake levels and heavy rain", "", "", "Orange", -5.90, 29.18),
    ("2023-04-12", "2023-04-13", "2023 Fort Lauderdale floods", "United States", "Fort Lauderdale, Florida", "pluvial-urban", "650 mm in 12 h over a flat drained city", "0", "", "", None, None),
    ("2023-04-20", "2023-05-10", "2023 African Great Lakes floods", "DR Congo; Rwanda; Uganda", "Kalehe, South Kivu; Western Rwanda", "flash", "Torrential rain, debris flows off steep slopes", "530+", "", "Orange", 0.78, 24.27),
    ("2023-05-01", "2023-05-03", "2023 Rwanda floods", "Rwanda", "Western and Northern provinces", "flash", "Heavy rain and landslides", "130", "", "Orange", -1.58, 29.93),
    ("2023-05-02", "2023-05-20", "2023 Emilia-Romagna floods", "Italy", "Ravenna, Forli, Faenza (23 rivers)", "riverine", "Two cut-off lows; half the annual rain in 36 h", "17", "50,000 displaced", "", None, None),
    ("2023-05-13", "2023-05-15", "Cyclone Mocha", "Myanmar; Bangladesh; India", "Rakhine, Cox's Bazar", "coastal", "Category 5 cyclone surge and rainfall", "463", "", "Red", 20.15, 92.90),
    ("2023-06-02", "2023-06-06", "2023 Haiti floods", "Haiti", "western departments", "flash", "Heavy rains on deforested terrain", "51", "18 missing", "", None, None),
    ("2023-06-06", "2023-06-20", "Destruction of the Kakhovka Dam", "Ukraine", "Lower Dnipro, Kherson Oblast", "dam-failure", "Wartime breach of a major hydro dam", "59-300", "80 settlements flooded", "", None, None),
    ("2023-06-14", "2023-06-16", "June 2023 Gujarat-Sindh floods (Biparjoy)", "India; Pakistan", "Kutch, Sindh", "compound", "Cyclone Biparjoy landfall", "", "", "Orange", 22.39, 71.75),
    ("2023-06-01", "2023-06-30", "2023 Samoa floods", "Samoa", "Savai'i", "flash", "300 mm in 24 h", "", "", "", None, None),
    ("2023-07-02", "2023-07-03", "July 2023 Chicago area flood", "United States", "Chicago metro, Illinois", "pluvial-urban", "230 mm in 18 h over combined sewers", "", "", "", None, None),
    ("2023-06-27", "2023-07-23", "2023 China Yangtze floods", "China", "Zhejiang, Yangtze delta", "riverine", "Meiyu front and typhoon rainfall", "", "", "Orange", 30.15, 120.08),
    ("2023-07-05", "2023-07-06", "Storm Poly", "Netherlands; Germany", "Benelux", "pluvial-urban", "Rare summer European windstorm", "2", "", "", None, None),
    ("2023-07-07", "2023-07-15", "2023 North India floods", "India", "Himachal Pradesh, Punjab, Delhi (Beas, Yamuna)", "riverine", "Monsoon surge meeting a western disturbance", "422", "38 missing", "Orange", 31.82, 77.35),
    ("2023-07-09", "2023-07-29", "July 2023 Northeastern US floods", "United States", "Vermont, New York", "flash", "Slow-moving storms on saturated ground", "11", "", "", None, None),
    ("2023-07-13", "2023-07-20", "2023 South Korea floods", "South Korea", "N. Chungcheong, N. Gyeongsang (Osong)", "compound", "Heaviest seasonal rain on record; underpass flooded", "47", "3 missing", "", None, None),
    ("2023-07-22", "2023-08-05", "2023 Nova Scotia floods", "Canada", "Halifax, West Hants", "flash", "250 mm in 24 h", "4", "", "", None, None),
    ("2023-07-20", "2023-07-25", "2023 Afghanistan floods", "Afghanistan", "seven provinces", "flash", "Heavy seasonal rain", "31", "41 missing", "", None, None),
    ("2023-07-01", "2023-07-31", "2023 Ulaanbaatar floods", "Mongolia", "Ulaanbaatar, Tuul River", "pluvial-urban", "Heavy summer rainfall", "", "", "", None, None),
    ("2023-07-29", "2023-08-10", "2023 Beijing-Tianjin-Hebei floods", "China", "Beijing, Zhuozhou, Hebei (Hai He)", "riverine", "Typhoon Doksuri remnants; heaviest rain in 140 yr", "81+", "1,500,000 evacuated", "", None, None),
    ("2023-08-04", "2023-08-07", "2023 Slovenia floods", "Slovenia; Austria; Croatia", "Sava, Mur, Drava", "riverine", "Record rainfall; worst disaster in Slovenian history", "7", "EUR 10bn", "", None, None),
    ("2023-08-14", "2023-08-16", "2023 Himalayan floods", "India", "Himachal Pradesh, Shimla", "flash", "300+ mm rain, landslides", "72", "20 missing", "", None, None),
    ("2023-08-16", "2023-08-18", "2023 Pakistan monsoon floods", "Pakistan", "Punjab, Sutlej and Ravi", "riverine", "Monsoon rains returning after 2022", "159", "", "Orange", 31.00, 72.00),
    ("2023-09-01", "2023-09-03", "September 2023 southwestern US floods", "United States", "Nevada, Arizona, California", "flash", "Monsoon thunderstorms on desert surfaces", "1", "70,000 stranded", "", None, None),
    ("2023-09-07", "2023-09-09", "2023 Hong Kong rainstorm", "Hong Kong; China", "Hong Kong, Shenzhen, Guangxi", "pluvial-urban", "Typhoon Haikui residual trough; 158 mm in 1 h", "15", "", "", None, None),
    ("2023-09-10", "2023-09-12", "Storm Daniel - Derna dam failures", "Libya", "Derna, Wadi Derna", "dam-failure", "Medicane rainfall burst two upstream dams", "5,951+", "8,000+ missing; 40,000 displaced", "Red", 32.76, 22.64),
    ("2023-09-05", "2023-09-08", "Storm Daniel - Thessaly floods", "Greece", "Thessaly plain, Pineios River", "riverine", "Medicane; up to 1,000 mm in 24 h", "17", "Farmland inundated for weeks", "", None, None),
    ("2023-09-04", "2023-09-10", "2023 Rio Grande do Sul floods", "Brazil", "Taquari valley, Rio Grande do Sul", "riverine", "Extratropical cyclone rainfall", "47", "46 missing", "", None, None),
    ("2023-09-21", "2023-09-22", "2023 southern New Zealand floods", "New Zealand", "Southland, Otago (Gore, Queenstown)", "riverine", "Heavy orographic rain", "", "", "", None, None),
    ("2023-09-24", "2023-09-25", "2023 Nagpur flood", "India", "Nagpur, Maharashtra", "pluvial-urban", "Cloudburst over the city", "4", "", "", None, None),
    ("2023-09-24", "2023-09-26", "2023 Western Cape floods", "South Africa", "Western Cape", "riverine", "Cut-off low, 24-25 September", "11", "80,000 without power", "", None, None),
    ("2023-09-25", "2023-09-27", "Jalisco flood (Autlan)", "Mexico", "Autlan de Navarro, Jalisco", "flash", "Relentless rain on a steep catchment", "8", "9 missing", "", None, None),
    ("2023-09-29", "2023-09-30", "September 2023 New York floods", "United States", "New York City, Brooklyn", "pluvial-urban", "TS Ophelia remnants stalled over the city", "0", "", "", None, None),
    ("2023-10-04", "2023-10-06", "2023 Sikkim flash floods", "India", "Teesta River, Sikkim", "glof", "South Lhonak glacial lake outburst; Teesta III dam destroyed", "92+", "Hydropower plant lost", "", None, None),
    ("2023-10-18", "2023-10-22", "Storm Babet", "United Kingdom; Denmark; Germany", "Angus, Derbyshire, Jutland", "compound", "Slow-moving low, rainfall plus surge", "8", "", "", None, None),
    ("2023-10-04", "2023-12-06", "2023 Somalia El Nino floods", "Somalia", "Shabelle and Juba (Beledweyne)", "riverine", "El Nino and positive IOD Deyr rains", "118", "1,200,000 displaced", "Orange", 8.37, 49.08),
    ("2023-10-23", "2023-12-06", "2023 Kenya floods", "Kenya", "Tana River, Garissa, Nairobi", "riverine", "El Nino short rains", "170+", "500,000 displaced", "Orange", 1.44, 38.43),
    ("2023-11-01", "2023-12-06", "2023 Ethiopia floods", "Ethiopia", "Somali and Oromia regions", "riverine", "El Nino short rains", "57", "1,500,000 affected", "Orange", 7.26, 43.54),
    ("2023-10-24", "2023-10-26", "Cyclone Hamoon flooding", "Bangladesh", "Chattogram, Cox's Bazar", "compound", "Cyclone landfall rainfall", "", "", "Orange", 21.18, 92.00),
    ("2023-10-01", "2023-10-31", "2023 Akosombo Dam spillage", "Ghana", "Lower Volta, Ada, Mepe", "dam-failure", "Controlled spill after record reservoir inflow", "", "35,000 displaced", "", None, None),
    ("2023-11-10", "2023-11-20", "November 2023 Central Florida floods", "United States", "Fellsmere, Vero Lake Estates", "pluvial-urban", "360 mm of rain on flat terrain", "0", "", "", None, None),
    ("2023-12-02", "2023-12-06", "2023 Pacific Northwest floods", "United States", "Western Washington, Oregon", "riverine", "Atmospheric river", "2", "", "", None, None),
    ("2023-12-18", "2024-01-03", "2023-24 German Christmas floods", "Germany", "Weser, Aller, Elbe, Lower Saxony", "riverine", "Weeks of rain on saturated ground", "", "", "Orange", 52.84, 9.08),
    ("2023-12-30", "2024-01-03", "2023-24 Pas-de-Calais floods", "France", "Nord-Pas-de-Calais, Loire estuary", "riverine", "Successive Atlantic depressions", "", "", "Orange", 47.22, -1.55),

    # ---- 2024 -----------------------------------------------------------
    ("2024-01-10", "2024-01-14", "2024 Portland, Maine flood", "United States", "Portland, coastal Maine", "coastal", "Astronomical high tide, surge and rainfall", "", "", "", None, None),
    ("2024-02-01", "2024-02-07", "February 2024 California atmospheric rivers", "United States", "Los Angeles, Santa Barbara", "flash", "Two atmospheric rivers in succession", "9", "", "", None, None),
    ("2024-02-03", "2024-06-12", "2024 Papua (Indonesia) floods", "Indonesia", "Central Papua highlands", "riverine", "Prolonged seasonal rainfall", "", "", "Orange", -4.49, 136.51),
    ("2024-02-29", "2024-09-04", "2024 Pakistan floods", "Pakistan", "Sindh, Balochistan, KP, Gilgit-Baltistan", "flash", "Unseasonal heavy rainfall", "100", "", "", None, None),
    ("2024-03-06", "2024-09-04", "2024 Afghanistan-Pakistan floods", "Afghanistan; Pakistan", "Baghlan, Ghor, Khyber Pakhtunkhwa", "flash", "Unusually heavy rain on bare catchments", "1,084", "40 missing", "Orange", 35.93, 64.62),
    ("2024-03-07", "2024-03-13", "2024 Sumatra flash floods", "Indonesia", "West Sumatra, North Sumatra", "flash", "Higher-than-normal monsoon rainfall", "26", "USD 10.5m", "", None, None),
    ("2024-03-18", "2024-03-22", "2024 Papua New Guinea floods", "Papua New Guinea", "East Sepik, Morobe", "compound", "Torrential rain combined with king tides", "23", "", "", None, None),
    ("2024-03-17", "2024-05-03", "2024 Burundi floods", "Burundi", "Lake Tanganyika, Rusizi plain", "riverine", "Record lake level and El Nino rains", "", "300,000 displaced", "Orange", -2.97, 29.19),
    ("2024-03-28", "2024-04-28", "2024 Tanzania floods", "Tanzania", "Rufiji, Dar es Salaam, Morogoro", "riverine", "El Nino-enhanced long rains", "155", "200,000 affected", "Orange", -6.82, 39.28),
    ("2024-03-28", "2024-04-10", "2024 Central Asian floods", "Kazakhstan; Russia", "Ural River, Orenburg, Kurgan", "snowmelt", "Rapid snowmelt freshet", "15", "120,000 evacuated", "Orange", 47.66, 50.81),
    ("2024-04-05", "2024-04-10", "Orsk Dam collapse", "Russia", "Orsk, Ural River", "dam-failure", "Embankment dam overtopped by the freshet", "15", "RUB 1.2bn", "", None, None),
    ("2024-04-16", "2024-04-30", "2024 Guangdong floods", "China", "Pearl and Bei rivers, Qingyuan", "riverine", "Torrential pre-flood-season rain", "52", "110,000 evacuated", "", None, None),
    ("2024-04-14", "2024-04-20", "2024 Persian Gulf floods", "UAE; Oman; Iran; Yemen", "Dubai, Sharjah, northern Oman", "flash", "Mesoscale convective system; heaviest rain in 75 yr", "46", "", "", None, None),
    ("2024-04-12", "2024-05-10", "2024 Kenya-Tanzania floods", "Kenya; Tanzania", "Nairobi, Tana and Athi basins", "compound", "Long rains amplified by a positive IOD", "522+", "503,661 displaced", "Orange", -1.28, 36.82),
    ("2024-04-29", "2024-04-30", "2024 Mai Mahiu flash flood", "Kenya", "Mai Mahiu, Nakuru County", "dam-failure", "Blocked culvert under a railway embankment failed", "61", "84 missing", "", None, None),
    ("2024-04-29", "2024-06-15", "2024 Rio Grande do Sul floods", "Brazil", "Porto Alegre, Guaiba, Taquari, Jacui", "riverine", "Stalled rainfall; worst Brazilian flood in decades", "181", "600,000+ displaced", "", None, None),
    ("2024-04-29", "2024-05-01", "2024 Ethiopia floods", "Ethiopia", "Oromia, Abay basin", "riverine", "Heavy seasonal rain", "", "", "Orange", 8.99, 35.82),
    ("2024-05-11", "2024-05-20", "2024 West Sumatra floods", "Indonesia", "Agam, Tanah Datar (Mt Marapi)", "compound", "Flash floods carrying cold lahars", "67", "20 missing", "", None, None),
    ("2024-05-26", "2024-05-28", "2024 Armenia-Georgia floods", "Armenia; Georgia", "Debed, Aghstev, Tashir rivers", "riverine", "Heavy rainfall; bridges collapsed", "4", "269 evacuated", "", None, None),
    ("2024-06-01", "2024-06-10", "2024 southern Germany floods", "Germany", "Bavaria, Baden-Wurttemberg (Danube)", "riverine", "Record June rainfall; several dams failed", "9", "3,000+ displaced", "", None, None),
    ("2024-06-01", "2024-06-05", "June 2024 South African storm complex", "South Africa", "Eastern Cape, KwaZulu-Natal", "compound", "Cut-off low with embedded tornadoes", "23+", "5+ missing", "", None, None),
    ("2024-06-11", "2024-06-14", "June 2024 South Florida floods", "United States", "Miami, Fort Lauderdale, Sarasota", "pluvial-urban", "Tropical wave stalled over the peninsula", "", "", "", None, None),
    ("2024-06-21", "2024-06-30", "2024 Switzerland floods", "Switzerland", "Valais, Ticino, Graubunden", "flash", "Storm series, debris flows, A13 severed", "18", "", "", None, None),
    ("2024-06-24", "2024-06-28", "2024 New Zealand East Coast floods", "New Zealand", "Hawke's Bay, Gisborne, Wairoa", "riverine", "Torrential rain", "", "400 properties flooded", "", None, None),
    ("2024-06-10", "2024-09-16", "2024 India monsoon floods", "India", "Assam, Bihar, Gujarat (Brahmaputra, Ganga)", "riverine", "Monsoon rainfall", "1,878+", "351,000+ displaced", "Orange", 27.13, 80.86),
    ("2024-06-15", "2024-07-31", "2024 China Yangtze and Dongting floods", "China", "Hunan, Jiangxi, Anhui (Dongting Lake)", "riverine", "Record meiyu rainfall; Dongting dyke breach", "71+", "Millions evacuated", "", None, None),
    ("2024-07-04", "2024-07-05", "2024 Lekki flood", "Nigeria", "Lekki, Lagos State", "pluvial-urban", "Heavy rain on reclaimed coastal land", "", "", "", None, None),
    ("2024-07-01", "2024-08-31", "2024 Yemen floods", "Yemen", "Hodeidah, Marib, Taiz", "flash", "Heavy rainfall on arid terrain", "100+", "Thousands displaced", "", None, None),
    ("2024-08-03", "2024-08-05", "2024 Sudan floods", "Sudan", "Blue Nile, Red Sea State", "riverine", "Seasonal rains during the civil war", "68+", "", "Orange", 8.79, 33.82),
    ("2024-08-25", "2024-08-27", "Arba'at Dam collapse", "Sudan", "Arba'at, Red Sea State", "dam-failure", "Dam overtopped and breached after torrential rain", "60+", "50,000 affected", "", None, None),
    ("2024-08-16", "2024-08-17", "2024 Thame GLOF", "Nepal", "Thame, Solukhumbu (Everest region)", "glof", "Two glacial lakes burst above the village", "0", "Village largely destroyed", "", None, None),
    ("2024-08-21", "2024-09-05", "August 2024 Bangladesh floods", "Bangladesh", "Feni, Cumilla (Gumti, Muhuri)", "compound", "Extreme rain plus upstream Dumbur dam release", "71", "502,501+ displaced", "", None, None),
    ("2024-09-01", "2024-10-17", "2024 Chad floods", "Chad", "Chari and Logone, N'Djamena", "riverine", "Worst seasonal flood in 30 years", "576", "1,900,000 affected", "Orange", 13.58, 14.38),
    ("2024-06-01", "2024-09-30", "2024 West African floods", "Nigeria; Niger; Chad; Mali; Cameroon", "Niger and Benue basins", "riverine", "Exceptional West African monsoon", "1,500+", "1,000,000+ displaced", "", None, None),
    ("2024-09-10", "2024-09-20", "Alau Dam collapse, Borno State", "Nigeria", "Maiduguri, Jere (Ngadda River)", "dam-failure", "Alau Dam collapsed after sustained rain", "150+", "70% of Maiduguri displaced", "", None, None),
    ("2024-09-12", "2024-09-18", "2024 Central European floods (Storm Boris)", "Austria; Czechia; Poland; Romania; Slovakia", "Oder, Morava, Danube", "riverine", "Genoa low; a season of rain in four days", "27", "9 missing", "Orange", 49.86, 16.96),
    ("2024-08-31", "2024-09-10", "2024 Vijayawada floods", "India", "Vijayawada, Andhra Pradesh (Budameru)", "riverine", "Record rain; Budameru rivulet breached", "35", "270,000 affected", "", None, None),
    ("2024-09-26", "2024-09-28", "2024 Nepal floods", "Nepal", "Kathmandu valley, Bagmati, Koshi", "riverine", "Heaviest rainfall recorded since 1970", "300+", "50+ missing", "Orange", 28.38, 84.00),
    ("2024-09-26", "2024-09-27", "2024 Jivitputrika drownings", "India", "Bihar, 15 districts", "riverine", "Festival bathing in swollen rivers", "46", "", "", None, None),
    ("2024-09-24", "2024-10-02", "Hurricane Helene", "United States; Mexico; Cuba", "Western North Carolina, Big Bend FL", "compound", "Orographic rainfall ahead of landfall, plus surge", "253", "USD 78bn", "", None, None),
    ("2024-10-02", "2024-10-05", "2024 Otago floods", "New Zealand", "Dunedin, North Otago, Clutha", "pluvial-urban", "Two months of rain in three days", "", "", "", None, None),
    ("2024-10-03", "2024-10-05", "2024 Bosnia and Herzegovina floods", "Bosnia and Herzegovina", "Jablanica, Konjic, Kiseljak", "compound", "Atmospheric river; quarry debris flow", "27", "", "Orange", 45.12, 17.00),
    ("2024-10-18", "2024-10-20", "2024 British Columbia floods", "Canada", "Southwestern British Columbia", "flash", "Atmospheric river, debris flows", "4", "", "", None, None),
    ("2024-10-20", "2024-10-26", "Cyclone Dana floods", "India", "Odisha, West Bengal", "compound", "Cyclone landfall rainfall and surge", "", "", "Red", 20.54, 84.69),
    ("2024-10-29", "2024-11-04", "2024 Spanish floods (Valencia DANA)", "Spain", "Valencia, Paiporta (Barranco del Poyo)", "flash", "Cold drop (DANA); a year of rain in 8 h", "241", "EUR 10bn+", "Orange", 39.42, -2.62),
    ("2024-11-07", "2024-11-12", "November 2024 Philippines floods", "Philippines", "Luzon, Bicol", "compound", "Four consecutive tropical cyclones", "", "", "Orange", 12.75, 122.73),
    ("2024-11-20", "2024-11-30", "Cyclone Robyn floods", "Indonesia", "Sumatra, Java", "flash", "Tropical cyclone rainfall", "41", "4 missing", "", None, None),
    ("2024-05-01", "2024-12-31", "2024 Nigeria floods", "Nigeria", "Borno, Niger, Benue basins", "riverine", "Prolonged heavy rainfall", "1,200+", "", "", None, None),
    ("2024-07-01", "2024-12-31", "2024 South Sudan floods", "South Sudan", "Sudd, White Nile, Warrap", "riverine", "Sustained Lake Victoria overflow", "", "735,000 impacted", "", None, None),
    ("2024-11-25", "2025-02-28", "2024-2025 SE and South Asia floods", "Malaysia; Thailand; Indonesia; Sri Lanka", "Kelantan, Narathiwat, Aceh", "riverine", "La Nina monsoon surge and Cyclone Fengal", "1,200+", "", "", None, None),

    # ---- 2025 -----------------------------------------------------------
    ("2025-01-12", "2025-01-14", "2025 Vale do Aco floods", "Brazil", "Ipatinga, Minas Gerais", "flash", "Stationary ZCAS convection", "12", "", "", None, None),
    ("2025-01-20", "2025-01-22", "2025 Pekalongan flood and landslide", "Indonesia", "Pekalongan, Central Java", "flash", "Heavy rain, landslide onto buildings", "25", "2 missing", "", None, None),
    ("2025-01-26", "2025-04-30", "2025 Queensland floods", "Australia", "Townsville, Ingham, western Qld", "riverine", "Slow tropical low; record Herbert River peak", "33", "2 direct, 31 from disease outbreak", "", None, None),
    ("2025-02-15", "2025-02-17", "February 2025 North American storm complex", "United States", "Kentucky, West Virginia, Virginia", "flash", "Storm system with tornadoes and flash flooding", "19", "", "", None, None),
    ("2025-02-17", "2025-02-24", "2025 Botswana floods", "Botswana", "Gaborone, Francistown, Ghanzi", "pluvial-urban", "Days of severe rainfall; dams overflowed", "", "Schools closed nationwide", "", None, None),
    ("2025-03-07", "2025-03-10", "2025 Bahia Blanca floods", "Argentina", "Bahia Blanca, Buenos Aires Province", "flash", "400 mm in 8 h, a year's rain in one day", "17", "200+ unaccounted", "", None, None),
    ("2025-01-01", "2025-04-17", "2025 Bolivia floods", "Bolivia", "all nine departments; Beni, La Paz", "riverine", "Prolonged anomalous wet season", "55+", "National emergency", "Orange", -16.51, -68.11),
    ("2025-03-28", "2025-04-17", "2025 DR Congo floods", "DR Congo", "Lake Tanganyika, Kinshasa", "riverine", "Heavy rains, record lake levels", "", "", "Orange", -5.90, 29.18),
    ("2025-05-01", "2025-05-14", "May 2025 DR Congo floods", "DR Congo", "Maniema, Kasai", "riverine", "Heavy seasonal rain", "", "", "Orange", -3.27, 27.87),
    ("2025-05-12", "2025-05-16", "May 2025 Mid-Atlantic US flood", "United States", "North Carolina, Virginia, Pennsylvania", "flash", "Slow-moving system", "1", "", "", None, None),
    ("2025-05-19", "2025-05-25", "2025 New South Wales floods", "Australia", "Mid North Coast, Taree (Manning River)", "riverine", "Stationary coastal trough; record peaks", "5", "50,000 isolated", "", None, None),
    ("2025-05-28", "2025-05-30", "2025 Mokwa flood", "Nigeria", "Mokwa, Niger State", "dam-failure", "Heavy rain, dam collapse, embankment failure", "500+", "600+ missing; 4,000 homes lost", "Orange", 9.30, 5.05),
    ("2025-06-09", "2025-06-18", "June 2025 South Africa floods", "South Africa", "Mthatha, Eastern Cape", "riverine", "Cold front with torrential rain and snow", "103", "Thousands homeless", "Orange", -31.59, 28.79),
    ("2025-06-13", "2025-06-18", "June 2025 DR Congo floods", "DR Congo", "Equateur, Congo River", "riverine", "High river stage and heavy rain", "", "", "Orange", -0.79, 18.03),
    ("2025-06-26", "2025-07-15", "Winter 2025 New Zealand floods", "New Zealand", "Tasman, Nelson, Marlborough", "riverine", "Successive atmospheric rivers", "1", "", "", None, None),
    ("2025-07-04", "2025-07-08", "July 2025 Central Texas floods", "United States", "Kerr County, Guadalupe River", "flash", "Mesoscale convective vortex with tropical moisture", "139+", "Camp Mystic; 117 deaths in Kerr Co.", "", None, None),
    ("2025-07-12", "2025-07-23", "2025 Philippine monsoon floods", "Philippines", "Luzon, Metro Manila", "pluvial-urban", "SW monsoon enhanced by TS Wipha and Co-May", "30", "", "Orange", 8.49, 124.66),
    ("2025-07-14", "2025-07-17", "July 2025 Pakistan floods", "Pakistan", "Khyber Pakhtunkhwa, Punjab", "flash", "Monsoon cloudbursts", "", "", "Orange", 33.71, 71.27),
    ("2025-07-15", "2025-09-21", "2025 South Sudan floods", "South Sudan", "Sudd wetland, White Nile", "riverine", "Sustained high Nile flows", "", "", "Orange", 9.00, 33.00),
    ("2025-07-16", "2025-08-20", "2025 South Korea floods", "South Korea", "Sancheong, Gapyeong", "flash", "Three successive record rainfall episodes", "23", "9 missing", "", None, None),
    ("2025-08-05", "2025-08-07", "2025 Uttarakhand flash flood (Dharali)", "India", "Dharali, Uttarkashi (Kheer Ganga)", "glof", "Cloudburst or glacial outburst; debris flow", "5+", "100+ missing", "", None, None),
    ("2025-08-09", "2025-08-11", "2025 Milwaukee area floods", "United States", "Milwaukee, Wauwatosa, Wisconsin", "pluvial-urban", "Record two-day rainfall", "", "", "", None, None),
    ("2025-08-14", "2025-08-16", "2025 Kishtwar flash flood (Chositi)", "India", "Kishtwar, Jammu and Kashmir", "flash", "Cloudburst over a pilgrimage route", "68", "36 missing", "", None, None),
    ("2025-08-14", "2025-08-26", "2025 Pakistan monsoon floods", "Pakistan", "Buner, Swat, KP and Punjab", "compound", "Pre-monsoon then monsoon; flash and riverine", "1,037+", "209+ missing", "Orange", 34.00, 71.48),
    ("2025-08-16", "2025-10-09", "2025 India-Pakistan floods", "India; Pakistan", "Punjab, Himachal, J&K (Chenab, Ravi, Sutlej)", "riverine", "Extreme monsoon over mountain headwaters", "", "Worst Punjab flood since 1988", "Orange", 31.37, 76.62),
    ("2025-08-30", "2025-08-31", "2025 Quezon City floods", "Philippines", "Quezon City, Metro Manila", "pluvial-urban", "Severe thunderstorms", "", "", "", None, None),
    ("2025-08-31", "2025-10-10", "2025 Nigeria floods", "Nigeria", "Sokoto, Niger, Borno", "riverine", "Seasonal rainfall", "538", "", "Orange", 13.75, 5.66),
    ("2025-09-16", "2025-09-25", "2025 Yemen floods", "Yemen", "Aden, Lahij", "flash", "Heavy rainfall on arid terrain", "", "", "Orange", 12.83, 44.92),
    ("2025-09-23", "2025-09-25", "Super Typhoon Ragasa floods", "China; Hong Kong; Philippines", "Guangdong, Hong Kong, Luzon", "compound", "Category 5 typhoon rainfall and surge", "", "", "Red", 22.35, 114.18),
    ("2025-09-23", "2025-09-24", "Ragasa barrier-lake outburst, Hualien", "Taiwan", "Guangfu, Hualien (Matai'an Creek)", "glof", "Landslide-dammed lake burst during the typhoon", "18+", "", "", None, None),
    ("2025-09-25", "2025-10-16", "2025 Northern Vietnam floods", "Vietnam", "Red River delta, Thai Nguyen, Bac Ninh", "riverine", "Cyclones Ragasa, Bualoi and Matmo in succession", "", "", "", None, None),
    ("2025-10-03", "2025-10-06", "2025 Nepal floods", "Nepal", "Ilam, Panchthar, eastern hills", "flash", "Post-monsoon cloudbursts and landslides", "50+", "", "Orange", 26.94, 87.92),
    ("2025-10-06", "2025-10-15", "October 2025 Mexican floods", "Mexico", "Veracruz, Hidalgo, Puebla", "compound", "Hurricane Priscilla and TS Raymond remnants", "84", "17 missing; 100,000 homes", "", None, None),
    ("2025-10-16", "2025-12-06", "2025 Central Vietnam floods", "Vietnam", "Hue, Da Nang, Hoi An", "riverine", "Record rainfall from stacked systems", "", "", "", None, None),
    ("2025-10-28", "2025-10-31", "Hurricane Melissa", "Jamaica; Cuba; Haiti", "western Jamaica, Santiago de Cuba", "compound", "Category 5 landfall; rainfall, surge, landslides", "90+", "", "Orange", 20.37, -76.43),
    ("2025-11-17", "2026-01-03", "2025-26 Nusa Tenggara floods", "Indonesia", "Sumbawa, West Nusa Tenggara", "riverine", "Prolonged monsoon rainfall", "", "", "Orange", -8.79, 117.15),
    ("2025-11-28", "2025-12-05", "Cyclone Ditwah", "Sri Lanka; India", "Sri Lanka hill country, Tamil Nadu", "compound", "Slow-moving cyclonic storm, extreme rainfall", "647", "183 missing", "Orange", 7.21, 80.64),
    ("2025-11-25", "2025-12-12", "2025 Southeast Asia floods (Cyclone Senyar)", "Indonesia; Thailand; Malaysia", "North Sumatra, Aceh, Hat Yai", "compound", "Rare equatorial cyclone plus monsoon surge", "1,100-1,500", "~512 missing; sources differ widely", "Red", 13.83, 100.57),
    ("2025-12-08", "2025-12-15", "2025 Pacific Northwest floods", "United States; Canada", "Western Washington, Fraser Valley", "riverine", "Among the strongest atmospheric rivers on record", "2", "", "", None, None),
    ("2025-12-22", "2026-01-26", "2025-26 Mozambique floods", "Mozambique", "Limpopo and Incomati basins", "riverine", "Weeks of rain overwhelmed reservoirs", "146", "Hundreds of thousands affected", "Orange", -20.16, 34.74),

    # ---- 2026 -----------------------------------------------------------
    ("2026-01-15", "2026-01-25", "January 2026 New Zealand storms", "New Zealand", "upper North Island", "flash", "Remnants of Tropical Disturbance 05F", "10", "", "", None, None),
    ("2026-01-10", "2026-01-20", "2026 Albanian floods", "Albania", "Durres, Vlore, Fier, Lezhe", "riverine", "Days of heavy rainfall", "1", "", "", None, None),
    ("2026-01-19", "2026-01-20", "January 2026 Limpopo floods", "Mozambique; South Africa; Zimbabwe", "Limpopo basin", "riverine", "Regional heavy rainfall", "", "", "Orange", -23.47, 29.40),
    ("2025-12-01", "2026-03-31", "2026 Zimbabwe floods", "Zimbabwe", "nationwide, 2025-26 rainy season", "riverine", "Heavy rains; rivers and streams overflowed", "100+", "", "", None, None),
    ("2026-01-01", "2026-03-31", "2026 Malawi floods", "Malawi", "southern agricultural districts", "riverine", "Heavy rainfall", "40+", "160,000 affected", "", None, None),
    ("2026-02-03", "2026-03-31", "2026 Acre floods", "Brazil", "Rio Branco, Acre River", "riverine", "Prolonged Amazonian wet season", "", "", "Orange", -9.05, -70.53),
    ("2026-02-10", "2026-02-20", "February 2026 New Zealand storms", "New Zealand", "Manawatu, Tararua, Banks Peninsula", "flash", "Wet weather system, heavy rain and slips", "1", "", "", None, None),
    ("2026-02-15", "2026-02-28", "2026 Zona da Mata floods", "Brazil", "Zona da Mata, Minas Gerais", "flash", "Extreme precipitation, landslides", "73", "Deadliest in Brazil since 2024", "", None, None),
    ("2026-02-01", "2026-04-30", "2026 Angola floods", "Angola", "Cunene, Benguela, Luanda", "compound", "Heavy rainfall across several provinces", "71", "1,956 displaced", "", None, None),
    ("2026-02-11", "2026-03-05", "2026 DR Congo floods", "DR Congo", "North Kivu, Lake Edward", "riverine", "Heavy seasonal rainfall", "", "", "Orange", -0.56, 28.71),
    ("2026-03-09", "2026-03-11", "March 2026 Ethiopia floods", "Ethiopia", "Southern Nations, Omo basin", "riverine", "Belg season rainfall", "", "", "Orange", 6.17, 37.26),
    ("2026-03-01", "2026-03-31", "2026 Oman floods", "Oman", "northern governorates", "flash", "Heavy rainfall on wadis", "10", "1 missing", "", None, None),
    ("2026-03-01", "2026-03-31", "March 2026 Hawaii floods", "United States", "Hawaii (statewide)", "flash", "Two successive Kona storms", "0", "USD 1bn+", "", None, None),
    ("2026-03-25", "2026-04-14", "2026 Afghanistan floods", "Afghanistan", "Helmand, Farah", "flash", "Spring rains on bare catchments", "", "", "Orange", 32.10, 63.95),
    ("2026-03-27", "2026-03-29", "2026 Dagestan flood", "Russia", "Makhachkala, coastal Dagestan", "flash", "Anomalous rainfall and landslides", "7", "Largest in the region in 100 yr", "", None, None),
    ("2026-03-01", "2026-05-31", "2026 Kenya floods", "Kenya", "Nairobi, central Kenya", "pluvial-urban", "Intense overnight rain; rivers overflowed", "112", "", "", None, None),
    ("2026-06-06", "2026-07-14", "June 2026 northwest China floods", "China", "Gansu, upper Yellow River", "riverine", "Heavy early-season rainfall", "", "", "Orange", 35.70, 103.28),
    ("2026-06-25", "2026-06-30", "2026 Ghana floods", "Ghana", "Accra, Weija, Spintex", "pluvial-urban", "Intense rain on a choked drainage network", "", "", "", None, None),
    ("2026-07-19", "2026-08-10", "2026 Assam floods", "India", "Sivasagar, Jorhat, Golaghat; Nagaland", "compound", "Cloudburst over Mon district plus monsoon surge", "100+", "700,000+ displaced", "", None, None),
    ("2026-07-25", "2026-07-31", "July 2026 Yangtze floods", "China", "Hubei, Three Gorges reach", "riverine", "Record meiyu rainfall", "", "", "Red", 30.83, 110.97),
    ("2026-07-31", "2026-09-27", "2026 Sichuan-Chongqing floods", "China", "Sichuan basin, Jialing River", "riverine", "Prolonged summer rainfall", "", "", "Orange", 31.30, 108.48),
    ("2026-06-01", "2026-09-30", "2026 Chittagong floods", "Bangladesh", "Satkania, Banshkhali, Cox's Bazar", "compound", "Monsoon rain plus upstream hill torrents", "50+", "800,000+ affected", "", None, None),
    ("2026-08-09", "2026-10-07", "2026 Tamil Nadu floods", "India", "Cauvery delta, central Tamil Nadu", "riverine", "Sustained monsoon rainfall", "", "", "Orange", 11.33, 78.61),
    ("2026-08-11", "2026-08-20", "2026 Indiana floods", "United States", "central and southern Indiana, Ohio, Kentucky", "flash", "Repeated rounds of thunderstorms", "7+", "", "", None, None),
    ("2026-08-13", "2026-08-18", "2026 Chiba flood", "Japan", "Chiba Prefecture, Kanto", "flash", "Record torrential rainband", "13+", "30 injured", "", None, None),
    ("2026-08-22", "2026-08-26", "August 2026 Fujian floods", "China", "Longyan, Fujian", "riverine", "Typhoon-season rainfall", "", "", "Orange", 25.08, 117.01),
    ("2026-08-26", "2026-09-10", "2026 Nepal-Tibet floods", "Nepal; China", "Trishuli and Bhotekoshi, Rasuwa; Gyirong", "glof", "Ice-rock collapse dammed then burst a river", "1,498+", "5,804+ missing; 9,287 injured", "Red", 27.30, 85.36),
    ("2026-08-29", "2026-08-30", "2026 Grand Canyon flood", "United States", "Bright Angel Creek, Arizona", "flash", "Monsoon rainfall in a confined canyon", "3", "82 rescued; biggest since 1966", "", None, None),
    ("2026-09-26", "2026-10-05", "2026 Bangkok floods", "Thailand", "Bangkok, Chao Phraya delta", "pluvial-urban", "300+ mm in 48 h from a tropical depression", "40", "Disaster emergency declared", "", None, None),
]
# fmt: on

# Continental and seasonal aggregates. These overlap the events above and must
# not be summed with them -- they are carried separately so totals stay usable.
AGGREGATES = [
    ("2022-01-01", "2022-12-31", "2022 Africa floods (aggregate)", "Africa, 20+ countries", "2,177 deaths; Nigeria worst affected"),
    ("2022-01-01", "2022-10-31", "2022 South Asian floods (aggregate)", "Afghanistan, Bangladesh, India, Nepal, Pakistan, Sri Lanka", "4,725 deaths; deadliest since 2020"),
    ("2022-01-01", "2022-12-31", "2022 Brazil floods and landslides (aggregate)", "Brazil", "365 deaths"),
    ("2023-02-01", "2023-12-31", "2023 Africa floods (aggregate)", "Africa, 15 countries", "2,683 deaths; 2,658 missing (Derna dominates)"),
    ("2023-03-01", "2023-12-31", "2023 South Asian floods (aggregate)", "South Asia", "2,309 deaths; 135 missing"),
    ("2024-01-01", "2025-02-28", "2024 European floods (aggregate)", "Europe, 10+ countries", "337+ deaths; Valencia and Storm Boris dominate"),
    ("2025-01-01", "2025-12-31", "2025 Africa floods (aggregate)", "Africa", "Hundreds of deaths; Mokwa and Eastern Cape dominate"),
]


LAT, LON, CSRC, SRC = 12, 13, 14, 15
ISOS, START, END = 4, 0, 1


# Registers whose dates are read out of prose rather than reported as dates.
# Only these can have the month-boundary artifact date_precision() looks for:
# IFRC GO and NOAA Storm Events both record a start and end somebody filed.
NARRATIVE_SOURCES = {"curated"}


def date_precision(start: str, end: str, source: str) -> str:
    """How well the source pinned the dates, read off the dates themselves.

    Curated rows come from narrative sources, and where a source described a
    season rather than an event the window landed on calendar month
    boundaries. That is measurable. Over all 595 events, a start on the 1st
    runs at 5.8% for windows of a week or less -- chance is 3.3% -- and 42.3%
    for windows of a month or more; ends on a month end go 2.4% to 44.2%. Both
    endpoints round is curated-only: 21 of 225 curated rows, 0 of 332 IFRC and
    0 of 38 NOAA.

    Returns, worst last:
      exact    both endpoints look like real dates
      partial  one endpoint fell on a month boundary
      month    a whole calendar month
      season   two or more whole calendar months

    A single round endpoint is only counted from 8 days up. Below that it runs
    at chance, so flagging it would mislabel real dates as guesses. It is also
    only counted for NARRATIVE_SOURCES: NOAA really did record three episodes
    ending on a month end, and calling those guesses would be wrong.
    """
    if source not in NARRATIVE_SOURCES:
        return "exact"
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    span = (b - a).days + 1
    opens, closes = a.day == 1, (b + timedelta(days=1)).day == 1
    if opens and closes and span >= 28:
        months = (b.year - a.year) * 12 + b.month - a.month + 1
        return "season" if months >= 2 else "month"
    if span >= 8 and (opens or closes):
        return "partial"
    return "exact"


def in_country(lat: float, lon: float, isos: str) -> bool:
    """True if the point falls in the box of any country the event lists."""
    checked = False
    for code in (c.strip() for c in isos.split(";")):
        box = BBOX.get(code)
        if not box:
            continue
        checked = True
        lo_lat, hi_lat, lo_lon, hi_lon = box
        if lo_lat <= lat <= hi_lat and lo_lon <= lon <= hi_lon:
            return True
    return not checked  # unknown country -> cannot judge, don't flag


def centroid(isos: list[str]) -> tuple[float, float] | None:
    boxes = [BBOX[c] for c in isos if c in BBOX]
    if not boxes:
        return None
    lat = sum((b[0] + b[1]) / 2 for b in boxes) / len(boxes)
    lon = sum((b[2] + b[3]) / 2 for b in boxes) / len(boxes)
    return round(lat, 3), round(lon, 3)


def duplicate_of(ev: dict, curated: list[list]) -> str | None:
    """The curated event this IFRC record most likely restates, if any.

    Country overlap plus a date window. The window is padded by 10 days for
    ordinary countries, because GO dates the start of an operation rather than
    the flood -- but not at all for large ones, where "same country, same
    fortnight" routinely means two unrelated floods a thousand km apart.
    """
    start = date.fromisoformat(ev["start"])
    ev_isos = set(ev["iso3"])
    best = None
    for r in curated:
        isos = set(r[ISOS].split(";"))
        shared = ev_isos & isos
        if not shared:
            continue
        pad = timedelta(days=0 if shared <= LARGE else 10)
        if date.fromisoformat(r[START]) - pad <= start <= date.fromisoformat(r[END]) + pad:
            if best is None:
                best = r[2]
    return best


def km_between(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dy = (lat2 - lat1) * 111.0
    dx = (lon2 - lon1) * 111.0 * cos(radians((lat1 + lat2) / 2))
    return hypot(dx, dy)


# How far from an existing row a NOAA episode may sit and still be the same
# flood, by how well that row is located. A country centroid carries no usable
# position, so those are matched on dates alone.
MATCH_KM = {"place": 150, "area": 400, "basin": 800, "gdacs": 300}


def noaa_duplicate_of(ep: dict, rows: list[list]) -> str | None:
    """The existing event this NOAA episode restates, if any.

    Within one country, country overlap is no evidence at all -- two US floods
    in the same week are routinely 3,000 km apart -- so this matches on
    distance instead, with the radius scaled to how precisely the existing row
    is placed, plus the NOAA episode's own spread.

    The spread term matters: Hurricane Ian is pinned at Fort Myers, but NOAA's
    Florida episode for it is a statewide centroid several hundred km away.
    Comparing a point to a point misses it; comparing the regions they each
    stand for does not.
    """
    pad = timedelta(days=3)
    e_start, e_end = date.fromisoformat(ep["start"]), date.fromisoformat(ep["end"])
    for r in rows:
        if "USA" not in r[ISOS].split(";"):
            continue
        if not (date.fromisoformat(r[START]) - pad <= e_end
                and e_start <= date.fromisoformat(r[END]) + pad):
            continue
        if r[CSRC] == "country":
            return r[2]
        if r[LAT] is None:
            continue
        reach = MATCH_KM.get(r[CSRC], 300) + ep.get("spread_km", 0)
        if km_between(ep["lat"], ep["lon"], r[LAT], r[LON]) <= reach:
            return r[2]
    return None


def main() -> int:
    out_dir = Path(__file__).resolve().parent.parent
    coords = json.loads((out_dir / "scripts" / "flood_event_coords.json").read_text())

    rows = []
    for r in sorted(ROWS, key=lambda r: (r[0], r[2])):
        r = list(r)
        isos = ";".join(ISO3.get(c.strip(), "???") for c in r[3].split(";"))
        lat, lon, csrc = r[10], r[11], "gdacs"
        if lat is None:
            hit = coords.get(r[2])
            lat, lon, csrc = (hit["lat"], hit["lon"], hit["precision"]) if hit else (None, None, "")
        rows.append(r[:4] + [isos, r[4], r[5], ""] + r[6:10]
                    + [lat, lon, csrc, "curated"])

    # Merge the IFRC GO register, skipping records that restate a curated event.
    ifrc_path = out_dir / "scripts" / "ifrc_flood_events.json"
    audit, added, collapsed = [], 0, 0
    inferred: dict = {}
    if ifrc_path.exists():
        curated = list(rows)
        # GO can hold several field reports for one flood. Collapse only the
        # unambiguous case -- identical country set and identical start date --
        # since a looser window would merge genuinely separate provincial
        # floods (West and Central Kalimantan, four days apart, are not one).
        seen_keys: set[tuple] = set()
        collapsed = 0
        for ev in json.loads(ifrc_path.read_text()):
            key = (tuple(sorted(ev["iso3"])), ev["start"])
            if key in seen_keys:
                collapsed += 1
                audit.append({"ifrc_id": ev["ifrc_id"], "start": ev["start"],
                              "iso3": ev["iso3"], "name": ev["name"],
                              "merged_as": None,
                              "duplicate_of": "another IFRC record, same country and date"})
                continue
            seen_keys.add(key)
            dup = duplicate_of(ev, curated)
            audit.append({"ifrc_id": ev["ifrc_id"], "start": ev["start"],
                          "iso3": ev["iso3"], "name": ev["name"],
                          "merged_as": None if dup else "new", "duplicate_of": dup})
            if dup:
                continue
            cen = centroid(ev["iso3"])
            aff = f"{ev['num_affected']:,} affected" if ev.get("num_affected") else ""
            guess, why = classify(f"{ev.get('name', '')}. {ev.get('summary', '')}")
            if guess:
                inferred[ev["ifrc_id"]] = {"name": ev["name"], "inferred": guess,
                                           "evidence": why}
            rows.append([
                ev["start"], ev["start"], ev["name"], "; ".join(ev["countries"]),
                ";".join(ev["iso3"]), "", "unclassified", guess,
                "not recorded by source", "", aff, "",
                cen[0] if cen else None, cen[1] if cen else None,
                "country" if cen else "", "ifrc",
            ])
            added += 1
        (out_dir / "scripts" / "ifrc_merge_audit.json").write_text(
            json.dumps(audit, indent=1) + "\n")
        (out_dir / "scripts" / "ifrc_type_inference.json").write_text(
            json.dumps(inferred, indent=1, sort_keys=True) + "\n")

    # Merge the significant US episodes from NOAA Storm Events.
    noaa_path = out_dir / "scripts" / "noaa_flood_events.json"
    noaa_audit, noaa_added = [], 0
    if noaa_path.exists():
        existing = list(rows)
        for ep in json.loads(noaa_path.read_text()):
            dup = noaa_duplicate_of(ep, existing)
            noaa_audit.append({"episode_id": ep["episode_id"], "start": ep["start"],
                               "name": ep["name"], "deaths": ep["deaths"],
                               "merged_as": None if dup else "new",
                               "duplicate_of": dup})
            if dup:
                continue
            sev = []
            if ep["injuries"]:
                sev.append(f"{ep['injuries']:,} injured")
            if ep["damage_usd"] >= 1e6:
                sev.append(f"${ep['damage_usd'] / 1e6:,.0f}m damage")
            where = ", ".join(ep["counties"][:4]) or ", ".join(ep["states"])
            rows.append([
                ep["start"], ep["end"], ep["name"], "United States", "USA",
                where, ep["flood_type"], "", ep["cause"],
                str(ep["deaths"]) if ep["deaths"] else "", "; ".join(sev), "",
                ep["lat"], ep["lon"], ep["precision"], "noaa",
            ])
            noaa_added += 1
        (out_dir / "scripts" / "noaa_merge_audit.json").write_text(
            json.dumps(noaa_audit, indent=1) + "\n")

    # Attach RFS reach candidates where the event is located well enough.
    reach_path = out_dir / "scripts" / "event_river_reaches.json"
    reaches = json.loads(reach_path.read_text()) if reach_path.exists() else {}
    for r in rows:
        hit = reaches.get(r[2])
        if not hit or not hit.get("candidates"):
            r.extend(["", "", "", ""])
        else:
            cands = hit["candidates"]
            r.append(";".join(str(c["river_id"]) for c in cands))
            r.append(hit["basis"])
            r.append(f"{cands[0]['dist_km']:.1f}")
            r.append(f"{cands[0]['drainage_km2']:.0f}")
        # Derived, so it re-derives with every new batch of events.
        r.append(date_precision(r[START], r[END], r[SRC]))

    rows.sort(key=lambda r: (r[START], r[2]))

    problems = [r for r in rows if r[LAT] is not None and not in_country(r[LAT], r[LON], r[ISOS])]
    for r in problems:
        print(f"  BOUNDS {r[2]}: ({r[LAT]}, {r[LON]}) is outside {r[ISOS]}", file=sys.stderr)
    missing = [r for r in rows if r[LAT] is None]
    for r in missing:
        print(f"  NO COORD {r[2]}", file=sys.stderr)
    unknown = [r for r in rows if "???" in r[ISOS]]
    for r in unknown:
        print(f"  NO ISO3 {r[2]}: {r[3]}", file=sys.stderr)

    csv_path = out_dir / "flood-events-2021-2026.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow(["" if v is None else v for v in r])

    cur = [r for r in rows if r[SRC] == "curated"]
    md_path = out_dir / "flood-events-2021-2026.md"
    with md_path.open("w", encoding="utf-8") as fh:
        fh.write("# Global flood events, 26 Oct 2021 - 26 Oct 2026\n\n")
        n_ifrc = sum(1 for r in rows if r[SRC] == "ifrc")
        n_noaa = sum(1 for r in rows if r[SRC] == "noaa")
        fh.write(
            f"{len(rows)} events from three registers, which are not equivalent "
            f"and should usually be filtered apart on `source`.\n\n"
            f"- **curated ({len(cur)})** - GDACS/GloFAS plus Wikipedia, global. "
            "Carries flood type, cause, death tolls and a located coordinate.\n"
            f"- **ifrc ({n_ifrc})** - IFRC GO operations register, "
            "bulk-imported. Broad country-and-date coverage, especially in "
            "Africa, Central America and small island states, but the source "
            "records no flood type, no cause, no death toll and no location "
            "below country level. Those rows are coverage, not detail.\n"
            f"- **noaa ({n_noaa})** - NOAA Storm Events, United States only, "
            "public domain. The richest rows here: flood type and cause come "
            "from NOAA's own fields and the coordinate is a real event "
            "centroid. Only episodes with at least 3 deaths or $50m in damage "
            "are included, out of 8,065 in the window, so the US is not "
            "over-represented by virtue of reporting better than anywhere "
            "else.\n\n"
            "US rows therefore come from two registers at different severity "
            "floors; do not read US flood frequency off this table.\n\n"
            "`flood_type` is evidence — a curated reading, or NOAA's own "
            "fields. `flood_type_inferred` is a **guess**, keyword-matched from "
            "GO prose for the rows that have no evidence, and it agreed with "
            "the curated reading only about half the time on a sample of 25. "
            "It is a lead to check, not a classification. Keep it out of any "
            "analysis.\n\n"
            "`rfs_river_ids` holds up to three RFS reaches to verify against, "
            "best first. Read `rfs_pick_basis` before using one: "
            "`channel-point` is hand-placed on the river that flooded and is "
            "the strongest, `at-location` trusts the event's own coordinate, "
            "and `largest-in-area` is only the biggest river in a vague region "
            "— a proxy, not the reach that flooded.\n\n"
            "Check `rfs_drainage_km2` before reading too much into a result. "
            "Small catchments are not a matching error — a flash flood on a "
            "desert wash really did happen on a Strahler 2 stream — but a "
            "reach of a few tens of km² is near the limit of what a global "
            "routing model resolves, so a miss there says more about "
            "resolution than about the forecast.\n\n"
            "`date_precision` is derived from the dates themselves, and it "
            "matters because a long window is two unrelated things at once. "
            "On a large basin it is a real hydrograph: the 2025 South Sudan "
            "floods ran 69 days because the Nile genuinely stayed up that "
            "long. Elsewhere it is a season the source never pinned to dates, "
            "and the window landed on calendar month boundaries — the 2026 "
            "Chittagong row reads 1 June to 30 September because that is the "
            "monsoon, not because it rained for 122 days. `exact` means both "
            "endpoints look like real dates; `partial` means one fell on a "
            "month boundary; `month` and `season` mean the whole window is "
            "calendar months and the real flood sits somewhere inside it. "
            "Only curated rows are ever flagged: IFRC and NOAA record dates "
            "somebody filed, so a NOAA episode that really ended on 30 June "
            "is not a guess, and they are all `exact` by construction.\n\n")
        fh.write("| Start | End | Event | Countries | ISO3 | Region / basin | Type | Type (inferred) | Cause | Deaths | Displaced / affected | GDACS | Lat | Lon | Coord | Source | RFS river ids | Pick basis | Dist km | Drainage km2 | Date precision |\n")
        fh.write("|" + "---|" * len(COLUMNS) + "\n")
        for r in rows:
            fh.write("| " + " | ".join(str(v) if v not in (None, "") else "-"
                                       for v in r) + " |\n")
        fh.write("\n## Aggregates (overlap the table above; do not sum)\n\n")
        fh.write("| Start | End | Series | Scope | Reported toll |\n|---|---|---|---|---|\n")
        for a in AGGREGATES:
            fh.write("| " + " | ".join(a) + " |\n")

    def tally(label: str, key, subset):
        counts: dict[str, int] = {}
        for r in subset:
            counts[key(r) or "none"] = counts.get(key(r) or "none", 0) + 1
        print(f"{label}:")
        for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
            print(f"  {k:<14} {v}")

    print(f"wrote {csv_path} and {md_path}: {len(rows)} events "
          f"({len(cur)} curated, {added} merged from IFRC GO)")
    if audit:
        dupes = sum(1 for a in audit if a["duplicate_of"] and "another IFRC" not in a["duplicate_of"])
        print(f"IFRC GO: {len(audit)} records, {dupes} matched a curated event, "
              f"{collapsed} collapsed as same-day twins, {added} added "
              "-> scripts/ifrc_merge_audit.json")
    if noaa_audit:
        nd = sum(1 for a in noaa_audit if a["duplicate_of"])
        print(f"NOAA: {len(noaa_audit)} episodes above threshold, {nd} matched an "
              f"existing event, {noaa_added} added -> scripts/noaa_merge_audit.json")
    classified = [r for r in rows if r[6] and r[6] != "unclassified"]
    tally("by flood_type (classified rows: curated + noaa)", lambda r: r[6], classified)
    tally("by source", lambda r: r[SRC], rows)
    tally("by coord_source", lambda r: r[CSRC], rows)
    DP = COLUMNS.index("date_precision")
    tally("by date_precision", lambda r: r[DP], rows)
    gd = sum(1 for r in cur if r[COLUMNS.index("gdacs_alert")])
    print(f"detected by GDACS/GloFAS: {gd}/{len(cur)} curated "
          f"({100 * gd // len(cur)}%)")
    print(f"bounds check: {len(rows) - len(problems) - len(missing)} passed, "
          f"{len(problems)} outside country, {len(missing)} without coordinates, "
          f"{len(unknown)} without ISO3")
    return 1 if (problems or missing or unknown) else 0


if __name__ == "__main__":
    sys.exit(main())
