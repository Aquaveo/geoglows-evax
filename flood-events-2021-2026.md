# Global flood events, 26 Oct 2021 - 26 Oct 2026

595 events from three registers, which are not equivalent and should usually be filtered apart on `source`.

- **curated (225)** - GDACS/GloFAS plus Wikipedia, global. Carries flood type, cause, death tolls and a located coordinate.
- **ifrc (332)** - IFRC GO operations register, bulk-imported. Broad country-and-date coverage, especially in Africa, Central America and small island states, but the source records no flood type, no cause, no death toll and no location below country level. Those rows are coverage, not detail.
- **noaa (38)** - NOAA Storm Events, United States only, public domain. The richest rows here: flood type and cause come from NOAA's own fields and the coordinate is a real event centroid. Only episodes with at least 3 deaths or $50m in damage are included, out of 8,065 in the window, so the US is not over-represented by virtue of reporting better than anywhere else.

US rows therefore come from two registers at different severity floors; do not read US flood frequency off this table.

`flood_type` is evidence — a curated reading, or NOAA's own fields. `flood_type_inferred` is a **guess**, keyword-matched from GO prose for the rows that have no evidence, and it agreed with the curated reading only about half the time on a sample of 25. It is a lead to check, not a classification. Keep it out of any analysis.

| Start | End | Event | Countries | ISO3 | Region / basin | Type | Type (inferred) | Cause | Deaths | Displaced / affected | GDACS | Lat | Lon | Coord | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-11-01 | 2021-11-30 | 2021 South India floods | India; Sri Lanka | IND;LKA | Tamil Nadu, Andhra Pradesh | pluvial-urban | - | Depression BOB 05 and NE monsoon low | 41 | - | Orange | 15.92 | 80.19 | gdacs | curated |
| 2021-11-04 | 2021-11-11 | 2021 Bosnia and Herzegovina floods | Bosnia and Herzegovina | BIH | nationwide | flash | - | Heavy rainfall | 0 | - | - | 44.0 | 17.9 | area | curated |
| 2021-11-05 | 2021-11-05 | Indonesia: West Kalimantan Floods | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2021-11-09 | 2021-11-09 | Indonesia: Central Kalimantan Province Floods 09/11 | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2021-11-13 | 2021-11-16 | 2021 Pacific Northwest floods | Canada; United States | CAN;USA | Fraser Valley, Sumas Prairie; Washington | riverine | - | Pineapple Express atmospheric river | 5 | - | - | 49.05 | -122.3 | place | curated |
| 2021-11-25 | 2021-11-25 | Malawi Tropical Storm Ana , Strong winds and stormy rains | Malawi | MWI | - | unclassified | compound | not recorded by source | - | - | - | -13.25 | 34.3 | country | ifrc |
| 2021-11-26 | 2021-11-26 | Indonesia: South Kalimantan - Flood (01/12) | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2021-11-27 | 2021-11-27 | Viet Nam: Heavy rain and flood in November 2021 | Viet Nam | VNM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2021-11-29 | 2021-11-29 | Inondations en République du Congo, 29/11/2021 | Congo | COG | - | unclassified | - | not recorded by source | - | - | - | -0.65 | 14.9 | country | ifrc |
| 2021-12-01 | 2021-12-01 | Australia QLD Floods 1/12 | Australia | AUS | - | unclassified | - | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2021-12-02 | 2021-12-02 | Australia NSW Floods 2/12 | Australia | AUS | - | unclassified | - | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2021-12-05 | 2021-12-05 | South Africa Floods 6/12/2021 | South Africa | ZAF | - | unclassified | - | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2021-12-15 | 2021-12-15 | Brazil - Floods | Brazil | BRA | - | unclassified | - | not recorded by source | - | - | - | -14.35 | -54.35 | country | ifrc |
| 2021-12-16 | 2022-01-10 | 2021-2022 Malaysian floods | Malaysia | MYS | Peninsular Malaysia, 8 states | riverine | - | Tropical Depression 29W landfall | 54 | 71,000 displaced | Orange | 4.81 | 100.98 | gdacs | curated |
| 2021-12-24 | 2022-01-05 | Late December 2021 Bahia floods | Brazil | BRA | Bahia | riverine | - | Record rainfall | 21 | 62,800 displaced | - | -14.8 | -39.6 | area | curated |
| 2021-12-28 | 2021-12-28 | Bolivia - inundaciones municipio de Sucre 1069 familias damnificadas | Bolivia | BOL | - | unclassified | - | not recorded by source | - | - | - | -16.3 | -63.55 | country | ifrc |
| 2021-12-28 | 2022-01-10 | Cyclone Seth flooding | Australia | AUS | SE Queensland | flash | - | Degenerated tropical cyclone remnant low | 5 | - | - | -25.5 | 152.7 | area | curated |
| 2021-12-28 | 2021-12-28 | Sao Tome and Principe : Floods 28/12/2021 | Sao Tome and Principe | STP | - | unclassified | - | not recorded by source | - | - | - | 0.9 | 6.95 | country | ifrc |
| 2022-01-01 | 2022-01-01 | Iran,flash flood 01/01/2022 | Iran, Islamic Republic of | IRN | - | unclassified | flash | not recorded by source | - | - | - | 32.4 | 53.7 | country | ifrc |
| 2022-01-04 | 2022-01-04 | Inundaciones en Izabal, Guatemala | Guatemala | GTM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2022-01-05 | 2022-01-05 | Pakistan-Balochistan Floods | Pakistan | PAK | - | unclassified | - | not recorded by source | - | - | - | 30.35 | 69.35 | country | ifrc |
| 2022-01-07 | 2022-01-07 | Brasil - Fortes Chuvas no Sul do Estado de Minas Gerais 001 - 01/2022 | Brazil | BRA | - | unclassified | - | not recorded by source | - | - | - | -14.35 | -54.35 | country | ifrc |
| 2022-01-09 | 2022-01-09 | FIJI: Flood Jan 2022 | Fiji | FJI | - | unclassified | - | not recorded by source | - | - | - | -16.7 | 178.4 | country | ifrc |
| 2022-01-10 | 2022-01-20 | 2022 Eastern Cape floods | South Africa | ZAF | Mdantsane, Eastern Cape | flash | - | Thunderstorm on a floodplain township | 20 | - | - | -32.93 | 27.76 | place | curated |
| 2022-01-12 | 2022-01-12 | Fiji - Tropical Cyclone Cody | Fiji | FJI | - | unclassified | compound | not recorded by source | - | - | - | -16.7 | 178.4 | country | ifrc |
| 2022-01-17 | 2022-01-18 | 2022 Montevideo flood | Uruguay | URY | Montevideo, Canelones | pluvial-urban | - | Extreme short-duration rainfall | 0 | - | - | -34.9 | -56.16 | place | curated |
| 2022-01-18 | 2022-02-09 | 2022 Antananarivo floods | Madagascar | MDG | Antananarivo | pluvial-urban | - | Tropical Storm Ana; 226 mm overnight | 34 | - | Orange | -18.8 | 47.23 | gdacs | curated |
| 2022-01-30 | 2022-01-30 | Ecuador - Inundaciones | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2022-01-31 | 2022-02-01 | 2022 Haiti floods | Haiti | HTI | Cap-Haitien, north | flash | - | Heavy rains | 10 | 2,500 families displaced | - | 19.76 | -72.2 | place | curated |
| 2022-02-01 | 2022-02-01 | Jamaica: Floods (2022-02-01) | Jamaica | JAM | - | unclassified | - | not recorded by source | - | - | - | 18.1 | -77.25 | country | ifrc |
| 2022-02-15 | 2022-02-16 | 2022 Petropolis floods | Brazil | BRA | Petropolis, Rio de Janeiro | flash | - | 258 mm in 3 h on steep urban slopes | 231 | - | - | -22.51 | -43.18 | place | curated |
| 2022-02-22 | 2022-05-10 | 2022 eastern Australia floods | Australia | AUS | SE Queensland, NSW (Brisbane, Lismore) | riverine | - | La Nina record rainfall on saturated ground | 27 | - | - | -28.2 | 153.1 | area | curated |
| 2022-02-25 | 2022-03-05 | 2022 Malaysian east coast floods | Malaysia | MYS | Kelantan, Terengganu | riverine | - | Continuous monsoon rainfall | - | 9,000+ displaced | - | 5.3 | 102.3 | area | curated |
| 2022-02-26 | 2022-03-10 | Destruction of the Kozarovychi Dam | Ukraine | UKR | Irpin River, Kyiv Oblast | dam-failure | - | Deliberate breach to halt an advance | - | 2,800 ha inundated | - | 50.63 | 30.32 | place | curated |
| 2022-03-01 | 2022-03-31 | 2022 Suriname floods | Suriname | SUR | eastern interior | riverine | - | La Nina suppressed the short dry season | - | - | - | 4.3 | -54.5 | area | curated |
| 2022-03-01 | 2022-03-01 | Ecuador - Inundaciones en Cotopaxi-Guayas-Los Ríos-El Oro-Loja | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2022-03-15 | 2022-03-15 | Lluvias e inundaciones | Chile | CHL | - | unclassified | - | not recorded by source | - | - | - | -36.7 | -71.1 | country | ifrc |
| 2022-03-19 | 2022-03-19 | Tunisia Floods | Tunisia | TUN | - | unclassified | - | not recorded by source | - | - | - | 33.9 | 9.6 | country | ifrc |
| 2022-03-22 | 2022-03-23 | Alabama floods, 22 March 2022 | United States | USA | Calhoun, Jefferson, Shelby, Talladega | flash | - | Heavy rain | 3 | - | - | 33.392 | -86.727 | area | noaa |
| 2022-04-01 | 2022-04-30 | 2022 Bukavu floods | DR Congo | COD | Bukavu, South Kivu | flash | - | Heavy rain on deforested slopes | 16 | - | - | -2.51 | 28.86 | place | curated |
| 2022-04-03 | 2022-04-11 | April 2022 Philippines floods (TS Megi) | Philippines | PHL | Mindanao, Visayas | compound | - | Tropical Storm Megi/Agaton rainfall | - | - | Orange | 8.4 | 124.71 | gdacs | curated |
| 2022-04-04 | 2022-04-04 | Kazakhstan - Flood (2022-04-04) | Kazakhstan | KAZ | - | unclassified | - | not recorded by source | - | - | - | 48.0 | 66.9 | country | ifrc |
| 2022-04-08 | 2022-04-18 | 2022 KwaZulu-Natal floods | South Africa | ZAF | Durban, eThekwini | flash | - | Cut-off low; 300+ mm in 24 h | 436 | 40,000+ displaced | Orange | -29.86 | 31.01 | gdacs | curated |
| 2022-04-13 | 2022-04-13 | Brasil - Fortes Chuvas no Sul do Estado do Ceará 001 - 04/2022 | Brazil | BRA | - | unclassified | - | not recorded by source | - | - | - | -14.35 | -54.35 | country | ifrc |
| 2022-04-15 | 2022-04-15 | SITREP Afectaciones Vaguada | Dominican Republic | DOM | - | unclassified | - | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2022-04-15 | 2022-04-15 | Uganda - Western Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-04-18 | 2022-04-18 | VENEZUELA: Floods | Venezuela | VEN | - | unclassified | - | not recorded by source | - | - | - | 6.45 | -66.55 | country | ifrc |
| 2022-04-26 | 2022-04-26 | Uganda - Northern Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-04-27 | 2022-04-27 | Flood in Kyela district, | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2022-04-27 | 2022-04-27 | Uganda - Eastern Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-04-27 | 2022-04-27 | Uruguay flood, April 2022 | Uruguay | URY | - | unclassified | - | not recorded by source | - | - | - | -32.5 | -55.8 | country | ifrc |
| 2022-04-28 | 2022-04-28 | Uganda - Eastern Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-04-29 | 2022-04-29 | Uganda - Eastern Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-04-30 | 2022-04-30 | Uganda - Eastern Region: Floods 04/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-05-01 | 2022-08-31 | 2022 Afghanistan floods | Afghanistan | AFG | Parwan, Logar, Khost | flash | - | Seasonal downpours on bare catchments | 670 | - | - | 34.3 | 69.5 | area | curated |
| 2022-05-02 | 2022-05-02 | Uganda - Eastern Region: Floods 05/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-05-03 | 2022-05-03 | Uganda - Eastern Region: Floods 05/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-05-05 | 2022-05-05 | Flood in Tajikistan, 5-6 May 2022 | Tajikistan | TJK | - | unclassified | - | not recorded by source | - | - | - | 38.85 | 71.25 | country | ifrc |
| 2022-05-05 | 2022-05-05 | Suriname: Flood - 2022-05 | Suriname | SUR | - | unclassified | - | not recorded by source | - | - | - | 3.95 | -56.0 | country | ifrc |
| 2022-05-15 | 2022-06-30 | 2022 India-Bangladesh floods (Sylhet) | India; Bangladesh | IND;BGD | Assam, Meghalaya, Sylhet (Barak, Surma) | riverine | - | Record pre-monsoon rain over Cherrapunji | 197 | 9,000,000 affected | - | 24.9 | 92.0 | area | curated |
| 2022-05-20 | 2022-05-30 | 2022 Northeastern Brazil floods | Brazil | BRA | Pernambuco (Recife), Alagoas | flash | - | Easterly wave disturbances; hillside slides | 109 | - | Orange | -7.08 | -36.06 | gdacs | curated |
| 2022-05-22 | 2022-05-22 | Guyana Floods May 2022 | Guyana | GUY | - | unclassified | - | not recorded by source | - | - | - | 4.85 | -58.9 | country | ifrc |
| 2022-05-23 | 2022-05-23 | Inondations suite aux pluies diluviennes à Principe | Sao Tome and Principe | STP | - | unclassified | - | not recorded by source | - | - | - | 0.9 | 6.95 | country | ifrc |
| 2022-05-26 | 2022-06-14 | 2022 China southern floods | China | CHN | Guangdong, Jiangxi (Pearl, Bei) | riverine | - | Prolonged meiyu front rainfall | - | - | Orange | 23.75 | 114.7 | gdacs | curated |
| 2022-06-01 | 2022-10-31 | 2022 Sudan floods | Sudan | SDN | Blue and White Nile | riverine | - | Seasonal Nile flood | - | 314,500 affected | - | 15.6 | 32.5 | area | curated |
| 2022-06-02 | 2022-06-02 | Belize Flood Hazard - June 2022 | Belize | BLZ | - | unclassified | - | not recorded by source | - | - | - | 17.15 | -88.35 | country | ifrc |
| 2022-06-04 | 2022-06-04 | Floods in the cities of Ash Shihr and Mukalla, Hadhramout Governorate, Yemen | Yemen | YEM | - | unclassified | - | not recorded by source | - | - | - | 15.55 | 48.55 | country | ifrc |
| 2022-06-10 | 2022-06-20 | 2022 Montana floods | United States | USA | Yellowstone River, Yellowstone NP | snowmelt | - | Rain-on-snow freshet | 1 | - | - | 45.4 | -110.6 | place | curated |
| 2022-06-10 | 2022-06-10 | Floods/Flash FLoods | Bosnia and Herzegovina | BIH | - | unclassified | flash | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2022-06-13 | 2022-06-13 | Wisconsin floods, 13 June 2022 | United States | USA | Milwaukee | riverine | - | Heavy rain | 3 | - | - | 42.978 | -87.947 | place | noaa |
| 2022-06-15 | 2022-10-31 | 2022 Pakistan floods | Pakistan | PAK | Sindh, Balochistan, Indus basin | compound | - | Record monsoon + glacier melt after heatwave | 1,739 | 33,000,000 affected; USD 40bn | Red | 36.0 | 75.0 | gdacs | curated |
| 2022-06-16 | 2022-06-16 | Côte d'Ivoire - Floods - 2022 | Côte d'Ivoire | CIV | - | unclassified | - | not recorded by source | - | - | - | 7.55 | -5.55 | country | ifrc |
| 2022-06-19 | 2022-07-10 | 2022 Silchar floods | India | IND | Silchar, Assam (Barak River) | dam-failure | - | Dyke breach at Bethkundi | 200+ | 5,400,000 affected | - | 24.83 | 92.78 | place | curated |
| 2022-06-22 | 2022-06-22 | heavy rains and strong wind | Georgia | GEO | - | unclassified | - | not recorded by source | - | - | - | 42.3 | 43.3 | country | ifrc |
| 2022-07-01 | 2022-09-30 | 2022 Chad floods | Chad | TCD | N'Djamena, Chari-Logone | riverine | - | Heaviest rains since 1990 | 22 | 442,000 affected | - | 12.11 | 15.05 | place | curated |
| 2022-07-01 | 2022-07-15 | 2022 New South Wales floods | Australia | AUS | Hawkesbury-Nepean, Sydney | riverine | - | East coast low on saturated catchments | 1 | 85,000 displaced | - | -33.6 | 150.8 | area | curated |
| 2022-07-07 | 2022-07-07 | Heavy rains in Shahen District -Al-Mahra Governorate -Yemen | Yemen | YEM | - | unclassified | - | not recorded by source | - | - | - | 15.55 | 48.55 | country | ifrc |
| 2022-07-08 | 2022-07-09 | 2022 Amarnath floods | India | IND | Amarnath, Jammu and Kashmir | flash | - | Cloudburst over a pilgrimage camp | 16 | 40+ missing | - | 34.21 | 75.5 | place | curated |
| 2022-07-21 | 2022-07-21 | New Mexico floods, 21 July 2022 | United States | USA | Mora, San Miguel | flash | - | Heavy rain over a burn scar | 3 | $2m damage | - | 35.955 | -105.42 | place | noaa |
| 2022-07-22 | 2022-08-05 | 2022 Iranian floods | Iran | IRN | Mazandaran, Yazd, Fars (21 provinces) | flash | - | Historic convective rainfall on arid terrain | 95 | 200+ missing | - | 32.5 | 54.0 | area | curated |
| 2022-07-23 | 2022-07-23 | Heavy rains in Yemen led to deaths and damage | Yemen | YEM | - | unclassified | - | not recorded by source | - | - | - | 15.55 | 48.55 | country | ifrc |
| 2022-07-24 | 2022-08-01 | July-August 2022 United States floods | United States | USA | St. Louis, E. Kentucky, Las Vegas | flash | - | Repeated training thunderstorms | 38 | - | - | 38.63 | -90.2 | area | curated |
| 2022-07-26 | 2022-08-01 | 2022 Appalachian floods | United States | USA | E. Kentucky, SW Virginia, S. West Virginia | flash | - | Training storms over steep hollows | 45 | - | - | 37.3 | -83.0 | area | curated |
| 2022-07-26 | 2022-07-29 | 2022 United Arab Emirates floods | UAE | ARE | Fujairah, Kalba, Ras Al Khaimah | flash | - | Heaviest rainfall in decades | 7 | - | - | 25.12 | 56.34 | place | curated |
| 2022-07-30 | 2022-07-30 | Inondation dans plusieurs régions en Mauritanie | Mauritania | MRT | - | unclassified | - | not recorded by source | - | - | - | 21.0 | -10.95 | country | ifrc |
| 2022-07-30 | 2022-07-30 | The Gambia 2022 Floods | Gambia, Republic of The | GMB | - | unclassified | - | not recorded by source | - | - | - | 13.45 | -15.35 | country | ifrc |
| 2022-07-31 | 2022-07-31 | Uganda – Eastern Region: Floods 07/2022 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2022-08-01 | 2022-11-08 | 2022 Ethiopia floods | Ethiopia | ETH | Gambela, Baro-Akobo | riverine | - | Prolonged seasonal rainfall | - | - | Orange | 8.25 | 34.59 | gdacs | curated |
| 2022-08-02 | 2022-08-02 | Sri Lanka: Extreme Weather | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2022-08-03 | 2022-08-15 | August 2022 Japan floods | Japan | JPN | Tohoku, Hokuriku | riverine | - | Stationary front record rainfall | - | - | Orange | 34.93 | 138.1 | gdacs | curated |
| 2022-08-05 | 2022-08-05 | Potential Riverine Floods in Trinidad | Trinidad and Tobago | TTO | - | unclassified | riverine | not recorded by source | - | - | - | 10.7 | -61.2 | country | ifrc |
| 2022-08-08 | 2022-08-09 | 2022 South Korea floods | South Korea | KOR | Seoul, Gangnam | pluvial-urban | - | Heaviest rainfall in 80 years | 9 | - | - | 37.5 | 127.04 | place | curated |
| 2022-08-08 | 2022-08-08 | Floods (August 2022) | Lao People's Democratic Republic | LAO | - | unclassified | compound | not recorded by source | - | - | - | 18.25 | 103.85 | country | ifrc |
| 2022-08-11 | 2022-08-28 | 2022 Uttar Pradesh monsoon floods | India | IND | Ganga plain, Uttar Pradesh | riverine | - | Monsoon surge | - | - | Orange | 27.13 | 80.86 | gdacs | curated |
| 2022-08-17 | 2022-08-20 | 2022 Qinghai floods | China | CHN | Datong County, Qinghai | flash | - | Rainstorm-triggered landslide diverted a river | 16 | 36 missing | - | 37.0 | 101.7 | place | curated |
| 2022-08-17 | 2022-08-17 | Floods in the rural territory of Lubutu province of Maniema | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2022-08-21 | 2022-08-22 | Texas floods, 21 August 2022 | United States | USA | Dallas, Ellis, Johnson, Kaufman | flash | - | Heavy rain | 1 | $1,353m damage | - | 32.672 | -96.842 | area | noaa |
| 2022-08-23 | 2022-08-23 | Floods in the provinces of Maniema, Sud-Ubangi and Haut-Uele | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2022-08-23 | 2022-08-28 | Tropical Storm Ma-on (Florita) | Philippines | PHL | Luzon | compound | - | Tropical storm rainfall | 7 | - | - | 17.0 | 121.7 | area | curated |
| 2022-08-27 | 2022-09-03 | 2022 Niger State floods | Nigeria | NGA | Niger River, central Nigeria | riverine | - | Seasonal rainfall | - | - | Orange | 8.73 | 5.76 | gdacs | curated |
| 2022-08-29 | 2022-08-29 | BEN: Flood 2022 | Benin | BEN | - | unclassified | - | not recorded by source | - | - | - | 9.3 | 2.35 | country | ifrc |
| 2022-09-01 | 2022-09-30 | 2022 Adamawa State flood | Nigeria | NGA | Adamawa, Benue River | compound | - | Heavy rain, river overflow, dam spill | 25 | 6,600,000 exposed | - | 9.2 | 12.48 | area | curated |
| 2022-09-02 | 2022-09-02 | Inondation à Bani | Mali | MLI | - | unclassified | - | not recorded by source | - | - | - | 17.55 | -4.0 | country | ifrc |
| 2022-09-02 | 2022-09-02 | Plovdiv Floods | Bulgaria | BGR | - | unclassified | - | not recorded by source | - | - | - | 42.75 | 25.5 | country | ifrc |
| 2022-09-05 | 2022-09-05 | Heavy rains and strong winds | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2022-09-06 | 2022-09-07 | 2022 Kasese District landslides | Uganda | UGA | Kasese, Rwenzori foothills | flash | - | Heavy rainfall, debris flow | 15 | - | - | 0.18 | 30.08 | place | curated |
| 2022-09-10 | 2022-11-15 | 2022 Nigeria floods | Nigeria | NGA | Niger-Benue confluence, Bayelsa, Anambra | compound | - | Record rains plus Lagdo Dam release (Cameroon) | 612 | 1,400,000 displaced | Red | 4.76 | 6.03 | gdacs | curated |
| 2022-09-14 | 2022-09-14 | Guinea: 2022 Kankan floods | Guinea | GIN | - | unclassified | - | not recorded by source | - | - | - | 9.9 | -11.35 | country | ifrc |
| 2022-09-14 | 2022-09-16 | Typhoon Muifa flooding | China; Taiwan | CHN;TWN | Shanghai, Zhejiang | compound | - | Typhoon Muifa landfall rainfall and surge | - | - | Red | 31.23 | 121.47 | gdacs | curated |
| 2022-09-15 | 2022-09-16 | 2022 Marche flood | Italy | ITA | Senigallia, Misa River | flash | - | Self-regenerating storm, 420 mm in 8 h | 12 | - | - | 43.71 | 13.22 | place | curated |
| 2022-09-16 | 2022-09-24 | Hurricane Fiona | Puerto Rico; Dominican Rep.; Canada | PRI;DOM;CAN | Puerto Rico; Atlantic Canada | compound | - | Tropical cyclone rainfall and surge | 29 | USD 3bn | - | 18.2 | -66.5 | area | curated |
| 2022-09-20 | 2022-09-20 | Heavy Rains | Honduras | HND | - | unclassified | - | not recorded by source | - | - | - | 14.75 | -86.25 | country | ifrc |
| 2022-09-24 | 2022-09-24 | Tropical Storm Ian | Jamaica | JAM | - | unclassified | compound | not recorded by source | - | - | - | 18.1 | -77.25 | country | ifrc |
| 2022-09-26 | 2022-09-26 | EL SALVADOR STRATIFIED ALERT FOR RAINS | El Salvador | SLV | - | unclassified | compound | not recorded by source | - | - | - | 13.8 | -88.9 | country | ifrc |
| 2022-09-26 | 2022-10-05 | Hurricane Ian | United States; Cuba | USA;CUB | SW Florida, Fort Myers | coastal | - | Category 4 storm surge plus inland rainfall | 161 | USD 112bn | - | 26.64 | -81.87 | place | curated |
| 2022-10-01 | 2022-12-15 | 2022 south eastern Australia floods | Australia | AUS | Victoria, NSW, Tasmania (Murray, Goulburn) | riverine | - | La Nina and negative IOD; repeated peaks | 7 | - | - | -36.2 | 145.0 | area | curated |
| 2022-10-01 | 2022-10-01 | Monsoon storms and floods | Viet Nam | VNM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2022-10-06 | 2022-10-06 | Monsoon Floods 2022 | Thailand | THA | - | unclassified | compound | not recorded by source | - | 485,906 affected | - | 13.05 | 101.5 | country | ifrc |
| 2022-10-14 | 2022-10-14 | Flash Floods | Sri Lanka | LKA | - | unclassified | flash | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2022-10-15 | 2022-10-20 | 2022 Balrampur floods | India | IND | Balrampur, Uttar Pradesh (Rapti) | riverine | - | Late heavy rainfall | - | 1,300 villages affected | - | 27.43 | 82.18 | place | curated |
| 2022-10-15 | 2022-10-16 | 2022 Greek floods | Greece | GRC | Crete | flash | - | Thunderstorm, 150 mm in under 12 h | 2 | - | - | 35.3 | 24.9 | area | curated |
| 2022-10-17 | 2022-10-17 | TGO:Flood - 2022-10 | Togo | TGO | - | unclassified | - | not recorded by source | - | - | - | 8.6 | 0.85 | country | ifrc |
| 2022-10-17 | 2022-10-29 | Tropical Storm Nalgae (Paeng) | Philippines | PHL | Maguindanao, Bicol | compound | - | Tropical storm rainfall, debris flows | - | - | Orange | 12.75 | 122.73 | gdacs | curated |
| 2022-10-20 | 2022-10-20 | Floods 2022 | Central African Republic | CAF | - | unclassified | riverine | not recorded by source | - | 24,758 affected | - | 6.65 | 20.95 | country | ifrc |
| 2022-10-24 | 2022-10-29 | Cyclone Sitrang flooding | Bangladesh | BGD | Barisal, Dhaka divisions | compound | - | Cyclone rainfall and surge | - | - | Orange | 24.48 | 90.29 | gdacs | curated |
| 2022-11-02 | 2022-11-02 | FLOODING COUPLED WITH WATERBORNE DISEASES | Congo | COG | - | unclassified | - | not recorded by source | - | - | - | -0.65 | 14.9 | country | ifrc |
| 2022-11-04 | 2022-11-04 | Tropical Depression | Dominican Republic | DOM | - | unclassified | compound | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2022-11-06 | 2022-11-06 | East Coast Monsoon | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2022-11-08 | 2022-11-08 | California floods, 8 November 2022 | United States | USA | Orange, Riverside, San Bernardino, San Diego | compound | - | Heavy rain | 3 | - | - | 33.855 | -117.268 | area | noaa |
| 2022-11-09 | 2022-11-09 | Panama flood, November 2022 | Panama | PAN | - | unclassified | - | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2022-11-18 | 2022-11-18 | Malaysia Floods 2022 (East Coast Monsoon) | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2022-11-24 | 2022-12-24 | 2022-2023 Saudi Arabia floods | Saudi Arabia | SAU | Jeddah, Mecca | flash | - | Torrential rain on hard arid surfaces | 2 | - | - | 21.49 | 39.19 | place | curated |
| 2022-11-26 | 2022-11-26 | Trinidad and Tobago: Floods | Trinidad and Tobago | TTO | - | unclassified | - | not recorded by source | - | - | - | 10.7 | -61.2 | country | ifrc |
| 2022-12-10 | 2023-01-23 | 2022-2023 Philippine floods | Philippines | PHL | Mindanao, Misamis Occidental/Oriental | riverine | - | Shear line and northeast monsoon | 97 | 25 missing | Orange | 11.33 | 125.0 | gdacs | curated |
| 2022-12-10 | 2022-12-10 | Bosnia and Herzegovina flood, December 2022 | Bosnia and Herzegovina | BIH | - | unclassified | riverine | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2022-12-10 | 2022-12-10 | Flash Floods in Gauteng and North West Province | South Africa | ZAF | - | unclassified | flash | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2022-12-12 | 2022-12-15 | 2022 Kinshasa floods | DR Congo | COD | Kinshasa | pluvial-urban | - | Heavy rain on unplanned settlements | 169 | - | Orange | -5.8 | 13.49 | gdacs | curated |
| 2022-12-12 | 2022-12-12 | Congo flood, December 2022 | Congo | COG | - | unclassified | - | not recorded by source | - | - | - | -0.65 | 14.9 | country | ifrc |
| 2022-12-12 | 2022-12-12 | in Antalya | Türkiye | TUR | - | unclassified | - | not recorded by source | - | - | - | 39.0 | 35.25 | country | ifrc |
| 2022-12-25 | 2022-12-25 | monsoon flood | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2022-12-27 | 2022-12-28 | 2022 Jordan floods | Jordan | JOR | Petra | flash | - | Historic rainstorm in a slot canyon | - | 1,700 evacuated | - | 30.32 | 35.45 | place | curated |
| 2022-12-31 | 2023-03-25 | 2022-2023 California floods | United States | USA | Central Coast, Sacramento, Pajaro | compound | - | Nine atmospheric rivers, levee breaches | 22+ | - | - | 36.9 | -121.7 | area | curated |
| 2023-01-19 | 2023-01-19 | Serbia January Floods 2023 | Serbia | SRB | - | unclassified | flash | not recorded by source | - | - | - | 44.2 | 20.95 | country | ifrc |
| 2023-01-22 | 2023-01-22 | Zambia flood, January 2023 | Zambia | ZMB | - | unclassified | riverine | not recorded by source | - | - | - | -13.15 | 27.85 | country | ifrc |
| 2023-01-27 | 2023-02-01 | 2023 Auckland Anniversary floods | New Zealand | NZL | Auckland, upper North Island | pluvial-urban | - | Atmospheric river; wettest day on record | 4 | - | - | -36.85 | 174.76 | place | curated |
| 2023-02-02 | 2023-02-02 | Winter Season 2023 | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2023-02-12 | 2023-02-16 | Cyclone Gabrielle | New Zealand | NZL | Hawke's Bay, Gisborne (Esk, Tutaekuri) | riverine | - | Ex-tropical cyclone on saturated catchments | 11 | NZD 14bn | - | -39.4 | 176.85 | area | curated |
| 2023-02-12 | 2023-02-12 | Tropical Cyclone Freddy Response | Mozambique | MOZ | - | unclassified | compound | not recorded by source | - | - | - | -18.65 | 35.55 | country | ifrc |
| 2023-02-18 | 2023-02-20 | 2023 Sao Paulo floods and landslides | Brazil | BRA | Sao Sebastiao, Sao Paulo coast | flash | - | 682 mm in 24 h, record for Brazil | 65 | 58 missing | - | -23.8 | -45.41 | place | curated |
| 2023-02-21 | 2023-03-15 | Cyclone Freddy | Malawi; Mozambique; Madagascar | MWI;MOZ;MDG | Shire River, Blantyre | compound | - | Longest-lived tropical cyclone on record | 1,434 | 2,300,000 affected | Orange | -15.31 | 35.33 | gdacs | curated |
| 2023-03-01 | 2023-03-01 | Northern Territory | Australia | AUS | - | unclassified | - | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2023-03-08 | 2023-03-08 | Slovenia: Floods | Slovenia | SVN | - | unclassified | flash | not recorded by source | - | 1,500,000 affected | - | 46.15 | 15.0 | country | ifrc |
| 2023-03-15 | 2023-03-15 | Heavy rains and floods in Yemen | Yemen | YEM | - | unclassified | - | not recorded by source | - | - | - | 15.55 | 48.55 | country | ifrc |
| 2023-03-18 | 2023-03-18 | FAKO floods | Cameroon | CMR | - | unclassified | pluvial-urban | not recorded by source | - | - | - | 7.35 | 12.3 | country | ifrc |
| 2023-03-18 | 2023-03-18 | Flood Santo Domingo | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2023-03-20 | 2023-04-14 | 2023 Somalia floods (Gu rains) | Somalia | SOM | Shabelle and Juba rivers | riverine | - | Gu season rains after prolonged drought | - | 460,000 displaced | Orange | 2.34 | 42.28 | gdacs | curated |
| 2023-03-21 | 2023-03-26 | Arizona floods, 21 March 2023 | United States | USA | Apache, Coconino, Gila, Navajo | snowmelt | - | Heavy rain on snowpack | 3 | - | - | 34.695 | -111.087 | area | noaa |
| 2023-03-22 | 2023-03-22 | Kenya flood, March 2023 | Kenya | KEN | - | unclassified | flash | not recorded by source | - | - | - | 0.15 | 37.9 | country | ifrc |
| 2023-03-23 | 2023-03-25 | Missouri floods, 23 March 2023 | United States | USA | Barry, Camden, Christian, Dent | compound | - | Heavy rain | 3 | 2 injured | - | 37.045 | -92.86 | area | noaa |
| 2023-03-24 | 2023-03-24 | Pando Floods 2023 | Bolivia | BOL | - | unclassified | - | not recorded by source | - | - | - | -16.3 | -63.55 | country | ifrc |
| 2023-03-29 | 2023-03-29 | Belarus floods response 2023 | Belarus | BLR | - | unclassified | - | not recorded by source | - | - | - | 53.7 | 27.95 | country | ifrc |
| 2023-04-01 | 2023-04-15 | 2023 Tanganyika floods | DR Congo | COD | Lake Tanganyika basin | riverine | - | Record lake levels and heavy rain | - | - | Orange | -5.9 | 29.18 | gdacs | curated |
| 2023-04-01 | 2023-04-01 | Mtwara | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-04-12 | 2023-04-13 | 2023 Fort Lauderdale floods | United States | USA | Fort Lauderdale, Florida | pluvial-urban | - | 650 mm in 12 h over a flat drained city | 0 | - | - | 26.12 | -80.14 | place | curated |
| 2023-04-12 | 2023-04-12 | Farvardin Flash flood | Iran, Islamic Republic of | IRN | - | unclassified | flash | not recorded by source | - | - | - | 32.4 | 53.7 | country | ifrc |
| 2023-04-12 | 2023-04-25 | Michigan floods, 12 April 2023 | United States | USA | Baraga, Delta, Dickinson, Gogebic | snowmelt | - | Heavy rain on snowpack | - | $57m damage | - | 46.387 | -88.128 | area | noaa |
| 2023-04-13 | 2023-04-13 | TANZANIA RUKWA FLOOD DISASTER | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-04-14 | 2023-04-14 | Burundi: Flood Gatumba 2023 | Burundi | BDI | - | unclassified | riverine | not recorded by source | - | - | - | -3.4 | 29.9 | country | ifrc |
| 2023-04-17 | 2023-04-17 | KYELA FLOODS | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-04-20 | 2023-05-10 | 2023 African Great Lakes floods | DR Congo; Rwanda; Uganda | COD;RWA;UGA | Kalehe, South Kivu; Western Rwanda | flash | - | Torrential rain, debris flows off steep slopes | 530+ | - | Orange | 0.78 | 24.27 | gdacs | curated |
| 2023-04-24 | 2023-04-24 | Floods in Chiquimula | Guatemala | GTM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2023-05-01 | 2023-05-03 | 2023 Rwanda floods | Rwanda | RWA | Western and Northern provinces | flash | - | Heavy rain and landslides | 130 | - | Orange | -1.58 | 29.93 | gdacs | curated |
| 2023-05-02 | 2023-05-20 | 2023 Emilia-Romagna floods | Italy | ITA | Ravenna, Forli, Faenza (23 rivers) | riverine | - | Two cut-off lows; half the annual rain in 36 h | 17 | 50,000 displaced | - | 44.3 | 11.9 | area | curated |
| 2023-05-13 | 2023-05-15 | Cyclone Mocha | Myanmar; Bangladesh; India | MMR;BGD;IND | Rakhine, Cox's Bazar | coastal | - | Category 5 cyclone surge and rainfall | 463 | - | Red | 20.15 | 92.9 | gdacs | curated |
| 2023-05-15 | 2023-05-15 | Flooding and High Winds in Franceville | Gabon | GAB | - | unclassified | - | not recorded by source | - | - | - | -0.8 | 11.6 | country | ifrc |
| 2023-05-15 | 2023-05-15 | Floods 15-15-2023 | Bosnia and Herzegovina | BIH | - | unclassified | - | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2023-05-25 | 2023-05-25 | Floods Quilmes 2023 | Argentina | ARG | - | unclassified | pluvial-urban | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2023-05-30 | 2023-05-30 | 30-05-2023 | Bosnia and Herzegovina | BIH | - | unclassified | - | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2023-06-01 | 2023-06-30 | 2023 Samoa floods | Samoa | WSM | Savai'i | flash | - | 300 mm in 24 h | - | - | - | -13.63 | -172.43 | area | curated |
| 2023-06-02 | 2023-06-06 | 2023 Haiti floods | Haiti | HTI | western departments | flash | - | Heavy rains on deforested terrain | 51 | 18 missing | - | 18.55 | -72.4 | area | curated |
| 2023-06-04 | 2023-06-04 | Emerald Floods | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2023-06-06 | 2023-06-20 | Destruction of the Kakhovka Dam | Ukraine | UKR | Lower Dnipro, Kherson Oblast | dam-failure | - | Wartime breach of a major hydro dam | 59-300 | 80 settlements flooded | - | 46.78 | 33.37 | place | curated |
| 2023-06-11 | 2023-06-11 | Amuru-kilak | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-06-12 | 2023-06-12 | June floods | Serbia | SRB | - | unclassified | flash | not recorded by source | - | - | - | 44.2 | 20.95 | country | ifrc |
| 2023-06-14 | 2023-06-16 | June 2023 Gujarat-Sindh floods (Biparjoy) | India; Pakistan | IND;PAK | Kutch, Sindh | compound | - | Cyclone Biparjoy landfall | - | - | Orange | 22.39 | 71.75 | gdacs | curated |
| 2023-06-23 | 2023-06-23 | Flash flooding due to adverse weather condition | Nigeria | NGA | - | unclassified | flash | not recorded by source | - | - | - | 9.05 | 8.65 | country | ifrc |
| 2023-06-23 | 2023-06-23 | Flooding in Ganja | Azerbaijan | AZE | - | unclassified | - | not recorded by source | - | - | - | 40.15 | 47.6 | country | ifrc |
| 2023-06-24 | 2023-06-24 | Floods in Neuquén | Argentina | ARG | - | unclassified | - | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2023-06-25 | 2023-06-25 | Monsoon Rain in Pakistan | Pakistan | PAK | - | unclassified | - | not recorded by source | - | - | - | 30.35 | 69.35 | country | ifrc |
| 2023-06-27 | 2023-07-23 | 2023 China Yangtze floods | China | CHN | Zhejiang, Yangtze delta | riverine | - | Meiyu front and typhoon rainfall | - | - | Orange | 30.15 | 120.08 | gdacs | curated |
| 2023-07-01 | 2023-07-31 | 2023 Ulaanbaatar floods | Mongolia | MNG | Ulaanbaatar, Tuul River | pluvial-urban | - | Heavy summer rainfall | - | - | - | 47.89 | 106.91 | place | curated |
| 2023-07-02 | 2023-07-03 | July 2023 Chicago area flood | United States | USA | Chicago metro, Illinois | pluvial-urban | - | 230 mm in 18 h over combined sewers | - | - | - | 41.88 | -87.63 | place | curated |
| 2023-07-05 | 2023-07-06 | Storm Poly | Netherlands; Germany | NLD;DEU | Benelux | pluvial-urban | - | Rare summer European windstorm | 2 | - | - | 52.4 | 4.9 | area | curated |
| 2023-07-07 | 2023-07-15 | 2023 North India floods | India | IND | Himachal Pradesh, Punjab, Delhi (Beas, Yamuna) | riverine | - | Monsoon surge meeting a western disturbance | 422 | 38 missing | Orange | 31.82 | 77.35 | gdacs | curated |
| 2023-07-07 | 2023-07-07 | in Western Black Sea Flood | Türkiye | TUR | - | unclassified | - | not recorded by source | - | - | - | 39.0 | 35.25 | country | ifrc |
| 2023-07-09 | 2023-07-29 | July 2023 Northeastern US floods | United States | USA | Vermont, New York | flash | - | Slow-moving storms on saturated ground | 11 | - | - | 44.26 | -72.58 | area | curated |
| 2023-07-13 | 2023-07-20 | 2023 South Korea floods | South Korea | KOR | N. Chungcheong, N. Gyeongsang (Osong) | compound | - | Heaviest seasonal rain on record; underpass flooded | 47 | 3 missing | - | 36.62 | 127.33 | place | curated |
| 2023-07-15 | 2023-07-15 | Pennsylvania floods, 15 July 2023 | United States | USA | Bucks | flash | - | Heavy rain | 7 | - | - | 40.297 | -74.894 | place | noaa |
| 2023-07-19 | 2023-07-19 | FLOODS FAKO | Cameroon | CMR | - | unclassified | - | not recorded by source | - | - | - | 7.35 | 12.3 | country | ifrc |
| 2023-07-20 | 2023-07-25 | 2023 Afghanistan floods | Afghanistan | AFG | seven provinces | flash | - | Heavy seasonal rain | 31 | 41 missing | - | 34.5 | 69.0 | area | curated |
| 2023-07-22 | 2023-08-05 | 2023 Nova Scotia floods | Canada | CAN | Halifax, West Hants | flash | - | 250 mm in 24 h | 4 | - | - | 44.9 | -63.8 | area | curated |
| 2023-07-29 | 2023-08-10 | 2023 Beijing-Tianjin-Hebei floods | China | CHN | Beijing, Zhuozhou, Hebei (Hai He) | riverine | - | Typhoon Doksuri remnants; heaviest rain in 140 yr | 81+ | 1,500,000 evacuated | - | 39.49 | 115.97 | area | curated |
| 2023-07-29 | 2023-07-29 | Llubias de Onda del Este Afectan a Guatemala | Guatemala | GTM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2023-07-31 | 2023-07-31 | Boghé Flood 2023 | Mauritania | MRT | - | unclassified | - | not recorded by source | - | - | - | 21.0 | -10.95 | country | ifrc |
| 2023-08-01 | 2023-08-01 | September 2023 Floods | Liberia | LBR | - | unclassified | coastal | not recorded by source | - | - | - | 6.45 | -9.4 | country | ifrc |
| 2023-08-01 | 2023-08-01 | Sudan Flash Floods | Sudan | SDN | - | unclassified | flash | not recorded by source | - | - | - | 15.45 | 30.2 | country | ifrc |
| 2023-08-02 | 2023-08-02 | Flooding in Barda | Azerbaijan | AZE | - | unclassified | - | not recorded by source | - | - | - | 40.15 | 47.6 | country | ifrc |
| 2023-08-02 | 2023-08-02 | Mudflows Kyrgyzstan Issyk-Kul province | Kyrgyzstan | KGZ | - | unclassified | - | not recorded by source | - | - | - | 41.2 | 74.75 | country | ifrc |
| 2023-08-02 | 2023-08-02 | VNM: Flood - 2023-08 - flash flood and landslide | Viet Nam | VNM | - | unclassified | flash | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2023-08-04 | 2023-08-07 | 2023 Slovenia floods | Slovenia; Austria; Croatia | SVN;AUT;HRV | Sava, Mur, Drava | riverine | - | Record rainfall; worst disaster in Slovenian history | 7 | EUR 10bn | - | 46.2 | 14.6 | area | curated |
| 2023-08-04 | 2023-08-04 | Liberia Floods | Liberia | LBR | - | unclassified | - | not recorded by source | - | - | - | 6.45 | -9.4 | country | ifrc |
| 2023-08-05 | 2023-08-05 | 2023 Imminent floods | Ghana | GHA | - | unclassified | flash | not recorded by source | - | - | - | 7.95 | -1.05 | country | ifrc |
| 2023-08-06 | 2023-08-06 | Coyah Floods | Guinea | GIN | - | unclassified | - | not recorded by source | - | - | - | 9.9 | -11.35 | country | ifrc |
| 2023-08-07 | 2023-08-07 | Extreme weather, flooding and land slides in Southern Norway | Norway | NOR | - | unclassified | - | not recorded by source | - | - | - | 64.55 | 17.85 | country | ifrc |
| 2023-08-07 | 2023-08-07 | Flash Flood and Landslide' in Chattogram Region | Bangladesh | BGD | - | unclassified | flash | not recorded by source | - | - | - | 23.6 | 90.35 | country | ifrc |
| 2023-08-07 | 2023-08-07 | Mongolia floods | Mongolia | MNG | - | unclassified | flash | not recorded by source | - | - | - | 46.85 | 103.8 | country | ifrc |
| 2023-08-12 | 2023-08-12 | Zhetisu Region | Kazakhstan | KAZ | - | unclassified | pluvial-urban | not recorded by source | - | - | - | 48.0 | 66.9 | country | ifrc |
| 2023-08-14 | 2023-08-16 | 2023 Himalayan floods | India | IND | Himachal Pradesh, Shimla | flash | - | 300+ mm rain, landslides | 72 | 20 missing | - | 31.1 | 77.17 | area | curated |
| 2023-08-16 | 2023-08-18 | 2023 Pakistan monsoon floods | Pakistan | PAK | Punjab, Sutlej and Ravi | riverine | - | Monsoon rains returning after 2022 | 159 | - | Orange | 31.0 | 72.0 | gdacs | curated |
| 2023-08-17 | 2023-08-17 | Imminent floods 2023 | Niger | NER | - | unclassified | - | not recorded by source | - | - | - | 17.6 | 8.05 | country | ifrc |
| 2023-08-19 | 2023-08-21 | California floods, 19 August 2023 | United States | USA | Inyo, San Bernardino | flash | - | Tropical system rainfall | - | $512m damage | - | 35.251 | -116.766 | area | noaa |
| 2023-08-20 | 2023-08-20 | Monsoon Rains in Pakistan | Pakistan | PAK | - | unclassified | - | not recorded by source | - | - | - | 30.35 | 69.35 | country | ifrc |
| 2023-08-22 | 2023-08-22 | Panama Floods | Panama | PAN | - | unclassified | compound | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2023-08-27 | 2023-08-27 | Floods/Mudflows/Landslides/Rockfalls, Tajikistan: | Tajikistan | TJK | - | unclassified | - | not recorded by source | - | - | - | 38.85 | 71.25 | country | ifrc |
| 2023-09-01 | 2023-09-01 | Liberia: Robertsport Floods | Liberia | LBR | - | unclassified | coastal | not recorded by source | - | - | - | 6.45 | -9.4 | country | ifrc |
| 2023-09-01 | 2023-09-03 | September 2023 southwestern US floods | United States | USA | Nevada, Arizona, California | flash | - | Monsoon thunderstorms on desert surfaces | 1 | 70,000 stranded | - | 40.78 | -119.21 | place | curated |
| 2023-09-04 | 2023-09-10 | 2023 Rio Grande do Sul floods | Brazil | BRA | Taquari valley, Rio Grande do Sul | riverine | - | Extratropical cyclone rainfall | 47 | 46 missing | - | -29.16 | -51.87 | area | curated |
| 2023-09-05 | 2023-09-05 | Burgas | Bulgaria | BGR | - | unclassified | - | not recorded by source | - | - | - | 42.75 | 25.5 | country | ifrc |
| 2023-09-05 | 2023-09-08 | Storm Daniel - Thessaly floods | Greece | GRC | Thessaly plain, Pineios River | riverine | - | Medicane; up to 1,000 mm in 24 h | 17 | Farmland inundated for weeks | - | 39.64 | 22.42 | area | curated |
| 2023-09-07 | 2023-09-09 | 2023 Hong Kong rainstorm | Hong Kong; China | HKG;CHN | Hong Kong, Shenzhen, Guangxi | pluvial-urban | - | Typhoon Haikui residual trough; 158 mm in 1 h | 15 | - | - | 22.32 | 114.17 | place | curated |
| 2023-09-10 | 2023-09-12 | Storm Daniel - Derna dam failures | Libya | LBY | Derna, Wadi Derna | dam-failure | - | Medicane rainfall burst two upstream dams | 5,951+ | 8,000+ missing; 40,000 displaced | Red | 32.76 | 22.64 | gdacs | curated |
| 2023-09-17 | 2023-09-17 | Bukedea-Korir | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-09-17 | 2023-09-17 | Flooding in Zagatala | Azerbaijan | AZE | - | unclassified | - | not recorded by source | - | - | - | 40.15 | 47.6 | country | ifrc |
| 2023-09-17 | 2023-09-18 | Illinois floods, 17 September 2023 | United States | USA | Cook | compound | - | Heavy rain | - | $50m damage | - | 41.732 | -87.572 | place | noaa |
| 2023-09-21 | 2023-09-22 | 2023 southern New Zealand floods | New Zealand | NZL | Southland, Otago (Gore, Queenstown) | riverine | - | Heavy orographic rain | - | - | - | -46.1 | 168.94 | area | curated |
| 2023-09-24 | 2023-09-25 | 2023 Nagpur flood | India | IND | Nagpur, Maharashtra | pluvial-urban | - | Cloudburst over the city | 4 | - | - | 21.15 | 79.09 | place | curated |
| 2023-09-24 | 2023-09-26 | 2023 Western Cape floods | South Africa | ZAF | Western Cape | riverine | - | Cut-off low, 24-25 September | 11 | 80,000 without power | - | -33.6 | 19.3 | area | curated |
| 2023-09-25 | 2023-09-27 | Jalisco flood (Autlan) | Mexico | MEX | Autlan de Navarro, Jalisco | flash | - | Relentless rain on a steep catchment | 8 | 9 missing | - | 19.77 | -104.37 | place | curated |
| 2023-09-28 | 2023-09-28 | #1 | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2023-09-28 | 2023-09-28 | Monsson Floods and Dengue out break | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | 75,734 affected | - | 7.9 | 80.75 | country | ifrc |
| 2023-09-29 | 2023-09-30 | September 2023 New York floods | United States | USA | New York City, Brooklyn | pluvial-urban | - | TS Ophelia remnants stalled over the city | 0 | - | - | 40.68 | -73.94 | place | curated |
| 2023-10-01 | 2023-10-31 | 2023 Akosombo Dam spillage | Ghana | GHA | Lower Volta, Ada, Mepe | dam-failure | - | Controlled spill after record reservoir inflow | - | 35,000 displaced | - | 6.0 | 0.5 | area | curated |
| 2023-10-01 | 2023-10-01 | EL NINO TANZANIA | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-10-04 | 2023-10-06 | 2023 Sikkim flash floods | India | IND | Teesta River, Sikkim | glof | - | South Lhonak glacial lake outburst; Teesta III dam destroyed | 92+ | Hydropower plant lost | - | 27.6 | 88.64 | place | curated |
| 2023-10-04 | 2023-12-06 | 2023 Somalia El Nino floods | Somalia | SOM | Shabelle and Juba (Beledweyne) | riverine | - | El Nino and positive IOD Deyr rains | 118 | 1,200,000 displaced | Orange | 8.37 | 49.08 | gdacs | curated |
| 2023-10-10 | 2023-10-10 | Bago Flood 2023 | Myanmar | MMR | - | unclassified | - | not recorded by source | - | - | - | 19.0 | 96.65 | country | ifrc |
| 2023-10-12 | 2023-10-12 | 2023-10 Floods in Western Cape | South Africa | ZAF | - | unclassified | - | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2023-10-16 | 2023-10-16 | FLOOD AND STRONG WIND | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-10-18 | 2023-10-22 | Storm Babet | United Kingdom; Denmark; Germany | GBR;DNK;DEU | Angus, Derbyshire, Jutland | compound | - | Slow-moving low, rainfall plus surge | 8 | - | - | 56.73 | -2.66 | area | curated |
| 2023-10-23 | 2023-12-06 | 2023 Kenya floods | Kenya | KEN | Tana River, Garissa, Nairobi | riverine | - | El Nino short rains | 170+ | 500,000 displaced | Orange | 1.44 | 38.43 | gdacs | curated |
| 2023-10-23 | 2023-10-23 | Pallisa-Chelekura Sub County | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-10-24 | 2023-10-26 | Cyclone Hamoon flooding | Bangladesh | BGD | Chattogram, Cox's Bazar | compound | - | Cyclone landfall rainfall | - | - | Orange | 21.18 | 92.0 | gdacs | curated |
| 2023-10-24 | 2023-10-24 | Inundaciones en el norte | Uruguay | URY | - | unclassified | - | not recorded by source | - | - | - | -32.5 | -55.8 | country | ifrc |
| 2023-10-26 | 2023-10-26 | heavy rain and strong wind linked to the El Nino phenomenon 2023 | Djibouti | DJI | - | unclassified | - | not recorded by source | - | - | - | 11.85 | 42.6 | country | ifrc |
| 2023-11-01 | 2023-12-06 | 2023 Ethiopia floods | Ethiopia | ETH | Somali and Oromia regions | riverine | - | El Nino short rains | 57 | 1,500,000 affected | Orange | 7.26 | 43.54 | gdacs | curated |
| 2023-11-01 | 2023-11-01 | Flood Field Update 2023 | Venezuela | VEN | - | unclassified | - | not recorded by source | - | 1,365 affected | - | 6.45 | -66.55 | country | ifrc |
| 2023-11-02 | 2023-11-02 | Adjumani-Arinyapi | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-11-04 | 2023-11-04 | Kakumiro-Nkooko | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-11-05 | 2023-11-05 | 11-2023 | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2023-11-05 | 2023-11-05 | Floods associated with cold front | Guatemala | GTM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2023-11-05 | 2023-11-05 | Kayunga-Bbale | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-11-06 | 2023-11-06 | Kayunga-Galilaya | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2023-11-06 | 2023-11-06 | Monsoon 2023 # 1 | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2023-11-06 | 2023-11-06 | extensive heavy rains | Belize | BLZ | - | unclassified | compound | not recorded by source | - | - | - | 17.15 | -88.35 | country | ifrc |
| 2023-11-08 | 2023-11-08 | East Coast Monsoon Flood 2023/24 | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2023-11-10 | 2023-11-20 | November 2023 Central Florida floods | United States | USA | Fellsmere, Vero Lake Estates | pluvial-urban | - | 360 mm of rain on flat terrain | 0 | - | - | 27.77 | -80.6 | place | curated |
| 2023-11-14 | 2023-11-14 | Flooding caused by Shearline and Low Pressure Area | Philippines | PHL | - | unclassified | - | not recorded by source | - | - | - | 12.85 | 121.75 | country | ifrc |
| 2023-11-17 | 2023-11-17 | Dominican Republic: Floods 2023 | Dominican Republic | DOM | - | unclassified | pluvial-urban | not recorded by source | - | 37,060 affected | - | 18.75 | -70.2 | country | ifrc |
| 2023-11-20 | 2023-11-20 | Alaska floods, 20 November 2023 | United States | USA | Craig Coastal, Wrangell Channels | flash | - | Heavy rain | 6 | 1 injured; $2m damage | - | 56.236 | -133.04 | place | noaa |
| 2023-11-28 | 2023-11-28 | 11-2023 Floods | Angola | AGO | - | unclassified | - | not recorded by source | - | - | - | -11.2 | 17.85 | country | ifrc |
| 2023-12-02 | 2023-12-06 | 2023 Pacific Northwest floods | United States | USA | Western Washington, Oregon | riverine | - | Atmospheric river | 2 | - | - | 48.0 | -122.1 | area | curated |
| 2023-12-03 | 2023-12-03 | Floods in four provinces of the DRC: Nord-Ubangi, Sud-Ubangi, Haut-Uélé and Tshopo | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2023-12-17 | 2023-12-17 | North East Monsoon | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2023-12-18 | 2024-01-03 | 2023-24 German Christmas floods | Germany | DEU | Weser, Aller, Elbe, Lower Saxony | riverine | - | Weeks of rain on saturated ground | - | - | Orange | 52.84 | 9.08 | gdacs | curated |
| 2023-12-18 | 2023-12-18 | Mozambique: Floods EAP | Mozambique | MOZ | - | unclassified | - | not recorded by source | - | - | - | -18.65 | 35.55 | country | ifrc |
| 2023-12-19 | 2023-12-19 | Localized flooding and landslide | Trinidad and Tobago | TTO | - | unclassified | flash | not recorded by source | - | - | - | 10.7 | -61.2 | country | ifrc |
| 2023-12-25 | 2023-12-25 | South East Queensland | Australia | AUS | - | unclassified | flash | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2023-12-26 | 2023-12-26 | FLOOD IN CONGO BRAZZAVILLE | Congo | COG | - | unclassified | - | not recorded by source | - | - | - | -0.65 | 14.9 | country | ifrc |
| 2023-12-29 | 2023-12-29 | 01-2024 Floods | Democratic Republic of Congo | COD | - | unclassified | riverine | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2023-12-30 | 2024-01-03 | 2023-24 Pas-de-Calais floods | France | FRA | Nord-Pas-de-Calais, Loire estuary | riverine | - | Successive Atlantic depressions | - | - | Orange | 47.22 | -1.55 | gdacs | curated |
| 2024-01-10 | 2024-01-14 | 2024 Portland, Maine flood | United States | USA | Portland, coastal Maine | coastal | - | Astronomical high tide, surge and rainfall | - | - | - | 43.66 | -70.26 | place | curated |
| 2024-01-10 | 2024-01-10 | North East Monsoon Rains 2024 | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2024-01-16 | 2024-01-16 | Effects of Shearline and Trough of LPA | Philippines | PHL | - | unclassified | - | not recorded by source | - | - | - | 12.85 | 121.75 | country | ifrc |
| 2024-01-25 | 2024-01-25 | QLD Severe Weather Jan-Feb 2024 | Australia | AUS | - | unclassified | compound | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2024-02-01 | 2024-02-07 | February 2024 California atmospheric rivers | United States | USA | Los Angeles, Santa Barbara | flash | - | Two atmospheric rivers in succession | 9 | - | - | 34.05 | -118.24 | area | curated |
| 2024-02-03 | 2024-06-12 | 2024 Papua (Indonesia) floods | Indonesia | IDN | Central Papua highlands | riverine | - | Prolonged seasonal rainfall | - | - | Orange | -4.49 | 136.51 | gdacs | curated |
| 2024-02-24 | 2024-02-24 | BDI: Flood-02-2024 | Burundi | BDI | - | unclassified | - | not recorded by source | - | - | - | -3.4 | 29.9 | country | ifrc |
| 2024-02-28 | 2024-02-28 | Flood emergency - Bolivia 2024 | Bolivia | BOL | - | unclassified | riverine | not recorded by source | - | - | - | -16.3 | -63.55 | country | ifrc |
| 2024-02-29 | 2024-09-04 | 2024 Pakistan floods | Pakistan | PAK | Sindh, Balochistan, KP, Gilgit-Baltistan | flash | - | Unseasonal heavy rainfall | 100 | - | - | 30.0 | 68.0 | area | curated |
| 2024-02-29 | 2024-02-29 | Jijel Floods | Algeria | DZA | - | unclassified | - | not recorded by source | - | - | - | 28.05 | 1.7 | country | ifrc |
| 2024-03-03 | 2024-03-03 | Flash Floods - Currents | Argentina | ARG | - | unclassified | flash | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2024-03-06 | 2024-09-04 | 2024 Afghanistan-Pakistan floods | Afghanistan; Pakistan | AFG;PAK | Baghlan, Ghor, Khyber Pakhtunkhwa | flash | - | Unusually heavy rain on bare catchments | 1,084 | 40 missing | Orange | 35.93 | 64.62 | gdacs | curated |
| 2024-03-07 | 2024-03-13 | 2024 Sumatra flash floods | Indonesia | IDN | West Sumatra, North Sumatra | flash | - | Higher-than-normal monsoon rainfall | 26 | USD 10.5m | - | -1.2 | 100.5 | area | curated |
| 2024-03-13 | 2024-03-13 | TS Filipo Flooding | Mozambique | MOZ | - | unclassified | compound | not recorded by source | - | - | - | -18.65 | 35.55 | country | ifrc |
| 2024-03-15 | 2024-03-15 | Flood Gualeguay - Entre Ríos | Argentina | ARG | - | unclassified | - | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2024-03-17 | 2024-05-03 | 2024 Burundi floods | Burundi | BDI | Lake Tanganyika, Rusizi plain | riverine | - | Record lake level and El Nino rains | - | 300,000 displaced | Orange | -2.97 | 29.19 | gdacs | curated |
| 2024-03-18 | 2024-03-22 | 2024 Papua New Guinea floods | Papua New Guinea | PNG | East Sepik, Morobe | compound | - | Torrential rain combined with king tides | 23 | - | - | -5.2 | 145.2 | area | curated |
| 2024-03-19 | 2024-03-19 | Floods La Plata | Argentina | ARG | - | unclassified | - | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2024-03-21 | 2024-03-21 | Uruguay flood, March 2024 | Uruguay | URY | - | unclassified | - | not recorded by source | - | - | - | -32.5 | -55.8 | country | ifrc |
| 2024-03-24 | 2024-03-24 | Maputo Floods | Mozambique | MOZ | - | unclassified | compound | not recorded by source | - | - | - | -18.65 | 35.55 | country | ifrc |
| 2024-03-27 | 2024-03-27 | Floods in several regions | Kazakhstan | KAZ | - | unclassified | - | not recorded by source | - | 86,000 affected | - | 48.0 | 66.9 | country | ifrc |
| 2024-03-28 | 2024-04-10 | 2024 Central Asian floods | Kazakhstan; Russia | KAZ;RUS | Ural River, Orenburg, Kurgan | snowmelt | - | Rapid snowmelt freshet | 15 | 120,000 evacuated | Orange | 47.66 | 50.81 | gdacs | curated |
| 2024-03-28 | 2024-04-28 | 2024 Tanzania floods | Tanzania | TZA | Rufiji, Dar es Salaam, Morogoro | riverine | - | El Nino-enhanced long rains | 155 | 200,000 affected | Orange | -6.82 | 39.28 | gdacs | curated |
| 2024-04-05 | 2024-04-10 | Orsk Dam collapse | Russia | RUS | Orsk, Ural River | dam-failure | - | Embankment dam overtopped by the freshet | 15 | RUB 1.2bn | - | 51.2 | 58.55 | place | curated |
| 2024-04-12 | 2024-05-10 | 2024 Kenya-Tanzania floods | Kenya; Tanzania | KEN;TZA | Nairobi, Tana and Athi basins | compound | - | Long rains amplified by a positive IOD | 522+ | 503,661 displaced | Orange | -1.28 | 36.82 | gdacs | curated |
| 2024-04-14 | 2024-04-20 | 2024 Persian Gulf floods | UAE; Oman; Iran; Yemen | ARE;OMN;IRN;YEM | Dubai, Sharjah, northern Oman | flash | - | Mesoscale convective system; heaviest rain in 75 yr | 46 | - | - | 25.2 | 55.27 | area | curated |
| 2024-04-16 | 2024-04-30 | 2024 Guangdong floods | China | CHN | Pearl and Bei rivers, Qingyuan | riverine | - | Torrential pre-flood-season rain | 52 | 110,000 evacuated | - | 23.68 | 113.03 | place | curated |
| 2024-04-16 | 2024-04-16 | Floods in South Kivu and Tanganyika provinces | Democratic Republic of Congo | COD | - | unclassified | riverine | not recorded by source | - | 141,975 affected | - | -4.05 | 21.75 | country | ifrc |
| 2024-04-17 | 2024-04-17 | South Africa flood, April 2024 | South Africa | ZAF | - | unclassified | - | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2024-04-20 | 2024-04-20 | Floods Kyrgyzstan | Kyrgyzstan | KGZ | - | unclassified | - | not recorded by source | - | - | - | 41.2 | 74.75 | country | ifrc |
| 2024-04-24 | 2024-04-24 | kasese-Busongora-Kilembe | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2024-04-28 | 2024-04-28 | Inundaciones Rep Dom Incidencia de la Depresión Tropical | Dominican Republic | DOM | - | unclassified | - | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2024-04-29 | 2024-05-01 | 2024 Ethiopia floods | Ethiopia | ETH | Oromia, Abay basin | riverine | - | Heavy seasonal rain | - | - | Orange | 8.99 | 35.82 | gdacs | curated |
| 2024-04-29 | 2024-04-30 | 2024 Mai Mahiu flash flood | Kenya | KEN | Mai Mahiu, Nakuru County | dam-failure | - | Blocked culvert under a railway embankment failed | 61 | 84 missing | - | -0.99 | 36.59 | place | curated |
| 2024-04-29 | 2024-06-15 | 2024 Rio Grande do Sul floods | Brazil | BRA | Porto Alegre, Guaiba, Taquari, Jacui | riverine | - | Stalled rainfall; worst Brazilian flood in decades | 181 | 600,000+ displaced | - | -30.03 | -51.23 | area | curated |
| 2024-05-01 | 2024-12-31 | 2024 Nigeria floods | Nigeria | NGA | Borno, Niger, Benue basins | riverine | - | Prolonged heavy rainfall | 1,200+ | - | - | 10.0 | 10.0 | area | curated |
| 2024-05-07 | 2024-05-07 | Uganda May 2024 Floods | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2024-05-07 | 2024-05-07 | Uruguay flood, May 2024 | Uruguay | URY | - | unclassified | - | not recorded by source | - | - | - | -32.5 | -55.8 | country | ifrc |
| 2024-05-11 | 2024-05-20 | 2024 West Sumatra floods | Indonesia | IDN | Agam, Tanah Datar (Mt Marapi) | compound | - | Flash floods carrying cold lahars | 67 | 20 missing | - | -0.38 | 100.47 | place | curated |
| 2024-05-22 | 2024-05-22 | Flood Grand Lomé | Togo | TGO | - | unclassified | - | not recorded by source | - | - | - | 8.6 | 0.85 | country | ifrc |
| 2024-05-26 | 2024-05-28 | 2024 Armenia-Georgia floods | Armenia; Georgia | ARM;GEO | Debed, Aghstev, Tashir rivers | riverine | - | Heavy rainfall; bridges collapsed | 4 | 269 evacuated | - | 41.1 | 44.66 | area | curated |
| 2024-06-01 | 2024-09-30 | 2024 West African floods | Nigeria; Niger; Chad; Mali; Cameroon | NGA;NER;TCD;MLI;CMR | Niger and Benue basins | riverine | - | Exceptional West African monsoon | 1,500+ | 1,000,000+ displaced | - | 12.0 | 9.0 | basin | curated |
| 2024-06-01 | 2024-06-10 | 2024 southern Germany floods | Germany | DEU | Bavaria, Baden-Wurttemberg (Danube) | riverine | - | Record June rainfall; several dams failed | 9 | 3,000+ displaced | - | 48.6 | 10.8 | area | curated |
| 2024-06-01 | 2024-06-05 | June 2024 South African storm complex | South Africa | ZAF | Eastern Cape, KwaZulu-Natal | compound | - | Cut-off low with embedded tornadoes | 23+ | 5+ missing | - | -30.6 | 30.1 | area | curated |
| 2024-06-10 | 2024-09-16 | 2024 India monsoon floods | India | IND | Assam, Bihar, Gujarat (Brahmaputra, Ganga) | riverine | - | Monsoon rainfall | 1,878+ | 351,000+ displaced | Orange | 27.13 | 80.86 | gdacs | curated |
| 2024-06-10 | 2024-06-10 | Nepal: Floods EAP, 2024 | Nepal | NPL | - | unclassified | flash | not recorded by source | - | - | - | 28.4 | 84.15 | country | ifrc |
| 2024-06-11 | 2024-06-11 | Hydrometeorological Event | Chile | CHL | - | unclassified | - | not recorded by source | - | - | - | -36.7 | -71.1 | country | ifrc |
| 2024-06-11 | 2024-06-14 | June 2024 South Florida floods | United States | USA | Miami, Fort Lauderdale, Sarasota | pluvial-urban | - | Tropical wave stalled over the peninsula | - | - | - | 25.9 | -80.2 | area | curated |
| 2024-06-12 | 2024-06-12 | Monrovia Floods | Liberia | LBR | - | unclassified | riverine | not recorded by source | - | - | - | 6.45 | -9.4 | country | ifrc |
| 2024-06-12 | 2024-06-12 | Storm and Flood | Bosnia and Herzegovina | BIH | - | unclassified | - | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2024-06-14 | 2024-06-14 | torrential rains in Abidjan & suburbs | Côte d'Ivoire | CIV | - | unclassified | - | not recorded by source | - | - | - | 7.55 | -5.55 | country | ifrc |
| 2024-06-15 | 2024-07-31 | 2024 China Yangtze and Dongting floods | China | CHN | Hunan, Jiangxi, Anhui (Dongting Lake) | riverine | - | Record meiyu rainfall; Dongting dyke breach | 71+ | Millions evacuated | - | 29.35 | 112.95 | area | curated |
| 2024-06-16 | 2024-06-16 | Floods and Other Effects Associated with Low Pressure System in Guatemala 16/06/2024 | Guatemala | GTM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2024-06-17 | 2024-06-17 | Floods in Jalal Abad region | Kyrgyzstan | KGZ | - | unclassified | flash | not recorded by source | - | - | - | 41.2 | 74.75 | country | ifrc |
| 2024-06-17 | 2024-06-17 | Zavkhan province flood | Mongolia | MNG | - | unclassified | flash | not recorded by source | - | - | - | 46.85 | 103.8 | country | ifrc |
| 2024-06-18 | 2024-06-18 | Flood in Ulaanbaatar No.1 | Mongolia | MNG | - | unclassified | riverine | not recorded by source | - | - | - | 46.85 | 103.8 | country | ifrc |
| 2024-06-20 | 2024-06-30 | Iowa floods, 20 June 2024 | United States | USA | Buena Vista, Cherokee, Clay, Dickinson | riverine | - | Heavy rain | 2 | $61m damage | - | 43.006 | -95.945 | area | noaa |
| 2024-06-20 | 2024-06-30 | South Dakota floods, 20 June 2024 | United States | USA | Aurora, Bon Homme, Brookings, Brule | riverine | - | Heavy rain | 1 | $101m damage | - | 43.445 | -97.277 | area | noaa |
| 2024-06-21 | 2024-06-30 | 2024 Switzerland floods | Switzerland | CHE | Valais, Ticino, Graubunden | flash | - | Storm series, debris flows, A13 severed | 18 | - | - | 46.3 | 8.3 | area | curated |
| 2024-06-24 | 2024-06-28 | 2024 New Zealand East Coast floods | New Zealand | NZL | Hawke's Bay, Gisborne, Wairoa | riverine | - | Torrential rain | - | 400 properties flooded | - | -39.03 | 177.42 | area | curated |
| 2024-07-01 | 2024-07-01 | 2024 Floods Simplified Early Action Protocol | Burundi | BDI | - | unclassified | - | not recorded by source | - | - | - | -3.4 | 29.9 | country | ifrc |
| 2024-07-01 | 2024-12-31 | 2024 South Sudan floods | South Sudan | SSD | Sudd, White Nile, Warrap | riverine | - | Sustained Lake Victoria overflow | - | 735,000 impacted | - | 8.5 | 30.0 | basin | curated |
| 2024-07-01 | 2024-08-31 | 2024 Yemen floods | Yemen | YEM | Hodeidah, Marib, Taiz | flash | - | Heavy rainfall on arid terrain | 100+ | Thousands displaced | - | 14.8 | 44.3 | area | curated |
| 2024-07-01 | 2024-07-01 | TJK: Flood-Mudflows | Tajikistan | TJK | - | unclassified | - | not recorded by source | - | - | - | 38.85 | 71.25 | country | ifrc |
| 2024-07-03 | 2024-07-03 | Hurricane Beryl | Costa Rica | CRI | - | unclassified | compound | not recorded by source | - | - | - | 9.65 | -84.25 | country | ifrc |
| 2024-07-04 | 2024-07-05 | 2024 Lekki flood | Nigeria | NGA | Lekki, Lagos State | pluvial-urban | - | Heavy rain on reclaimed coastal land | - | - | - | 6.44 | 3.55 | place | curated |
| 2024-07-09 | 2024-07-09 | Bangladesh: Floods EAP, 2024 | Bangladesh | BGD | - | unclassified | - | not recorded by source | - | - | - | 23.6 | 90.35 | country | ifrc |
| 2024-07-10 | 2024-07-11 | Vermont floods, 10 July 2024 | United States | USA | Addison, Caledonia, Chittenden, Essex | flash | - | Tropical system rainfall | 3 | $13m damage | - | 44.465 | -72.454 | area | noaa |
| 2024-07-16 | 2024-07-16 | Guinea Bissau Flood | Guinea-Bissau | GNB | - | unclassified | - | not recorded by source | - | - | - | 11.75 | -15.2 | country | ifrc |
| 2024-08-03 | 2024-08-05 | 2024 Sudan floods | Sudan | SDN | Blue Nile, Red Sea State | riverine | - | Seasonal rains during the civil war | 68+ | - | Orange | 8.79 | 33.82 | gdacs | curated |
| 2024-08-08 | 2024-08-08 | Uganda Floods Western Region - Ntoroko District August 2024 | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2024-08-09 | 2024-08-09 | New York floods, 9 August 2024 | United States | USA | Broome, Delaware, Otsego, Seneca | flash | - | Tropical system rainfall | - | $66m damage | - | 42.241 | -76.815 | area | noaa |
| 2024-08-16 | 2024-08-17 | 2024 Thame GLOF | Nepal | NPL | Thame, Solukhumbu (Everest region) | glof | - | Two glacial lakes burst above the village | 0 | Village largely destroyed | - | 27.85 | 86.65 | place | curated |
| 2024-08-18 | 2024-08-18 | Connecticut floods, 18 August 2024 | United States | USA | Fairfield, New Haven | flash | - | Heavy rain | 3 | - | - | 41.363 | -73.259 | place | noaa |
| 2024-08-21 | 2024-09-05 | August 2024 Bangladesh floods | Bangladesh | BGD | Feni, Cumilla (Gumti, Muhuri) | compound | - | Extreme rain plus upstream Dumbur dam release | 71 | 502,501+ displaced | - | 23.01 | 91.4 | place | curated |
| 2024-08-21 | 2024-08-21 | Flood AA | Ethiopia | ETH | - | unclassified | riverine | not recorded by source | - | - | - | 9.2 | 40.45 | country | ifrc |
| 2024-08-25 | 2024-08-27 | Arba'at Dam collapse | Sudan | SDN | Arba'at, Red Sea State | dam-failure | - | Dam overtopped and breached after torrential rain | 60+ | 50,000 affected | - | 19.8 | 37.08 | place | curated |
| 2024-08-27 | 2024-08-27 | Tebessa - Floods | Algeria | DZA | - | unclassified | - | not recorded by source | - | - | - | 28.05 | 1.7 | country | ifrc |
| 2024-08-31 | 2024-09-10 | 2024 Vijayawada floods | India | IND | Vijayawada, Andhra Pradesh (Budameru) | riverine | - | Record rain; Budameru rivulet breached | 35 | 270,000 affected | - | 16.51 | 80.65 | place | curated |
| 2024-09-01 | 2024-10-17 | 2024 Chad floods | Chad | TCD | Chari and Logone, N'Djamena | riverine | - | Worst seasonal flood in 30 years | 576 | 1,900,000 affected | Orange | 13.58 | 14.38 | gdacs | curated |
| 2024-09-06 | 2024-09-06 | South Algeria Floods | Algeria | DZA | - | unclassified | - | not recorded by source | - | - | - | 28.05 | 1.7 | country | ifrc |
| 2024-09-07 | 2024-09-07 | Uganda Floods (SOND) Western Region - Kasese District September 2024 | Uganda | UGA | - | unclassified | riverine | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2024-09-08 | 2024-09-08 | Myanmar: Typhoon YAGI - September 2024 | Myanmar | MMR | - | unclassified | compound | not recorded by source | - | - | - | 19.0 | 96.65 | country | ifrc |
| 2024-09-10 | 2024-09-20 | Alau Dam collapse, Borno State | Nigeria | NGA | Maiduguri, Jere (Ngadda River) | dam-failure | - | Alau Dam collapsed after sustained rain | 150+ | 70% of Maiduguri displaced | - | 11.83 | 13.15 | place | curated |
| 2024-09-11 | 2024-09-12 | Louisiana floods, 11 September 2024 | United States | USA | Ascension, Assumption, Jefferson, Lafourche | flash | - | Tropical system rainfall | - | 1 injured; $129m damage | - | 30.052 | -90.568 | area | noaa |
| 2024-09-12 | 2024-09-18 | 2024 Central European floods (Storm Boris) | Austria; Czechia; Poland; Romania; Slovakia | AUT;CZE;POL;ROU;SVK | Oder, Morava, Danube | riverine | - | Genoa low; a season of rain in four days | 27 | 9 missing | Orange | 49.86 | 16.96 | gdacs | curated |
| 2024-09-13 | 2024-09-13 | Heavy Rain and Flooding | Germany | DEU | - | unclassified | - | not recorded by source | - | - | - | 51.15 | 10.45 | country | ifrc |
| 2024-09-16 | 2024-09-16 | Senegal: Flooding | Senegal | SEN | - | unclassified | - | not recorded by source | - | - | - | 14.5 | -14.45 | country | ifrc |
| 2024-09-16 | 2024-09-16 | Sierra Leone flood, September 2024 | Sierra Leone | SLE | - | unclassified | - | not recorded by source | - | - | - | 8.5 | -11.8 | country | ifrc |
| 2024-09-17 | 2024-09-17 | West Coast | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2024-09-24 | 2024-10-02 | Hurricane Helene | United States; Mexico; Cuba | USA;MEX;CUB | Western North Carolina, Big Bend FL | compound | - | Orographic rainfall ahead of landfall, plus surge | 253 | USD 78bn | - | 35.6 | -82.55 | area | curated |
| 2024-09-26 | 2024-09-27 | 2024 Jivitputrika drownings | India | IND | Bihar, 15 districts | riverine | - | Festival bathing in swollen rivers | 46 | - | - | 25.6 | 85.1 | area | curated |
| 2024-09-26 | 2024-09-28 | 2024 Nepal floods | Nepal | NPL | Kathmandu valley, Bagmati, Koshi | riverine | - | Heaviest rainfall recorded since 1970 | 300+ | 50+ missing | Orange | 28.38 | 84.0 | gdacs | curated |
| 2024-09-29 | 2024-09-29 | Panama Flood | Panama | PAN | - | unclassified | - | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2024-10-02 | 2024-10-05 | 2024 Otago floods | New Zealand | NZL | Dunedin, North Otago, Clutha | pluvial-urban | - | Two months of rain in three days | - | - | - | -45.87 | 170.5 | area | curated |
| 2024-10-03 | 2024-10-05 | 2024 Bosnia and Herzegovina floods | Bosnia and Herzegovina | BIH | Jablanica, Konjic, Kiseljak | compound | - | Atmospheric river; quarry debris flow | 27 | - | Orange | 45.12 | 17.0 | gdacs | curated |
| 2024-10-09 | 2024-10-10 | Florida floods, 9 October 2024 | United States | USA | Brevard, Indian River, Lake, Orange | compound | - | Tropical system rainfall | - | $295m damage | - | 28.351 | -81.105 | area | noaa |
| 2024-10-10 | 2024-10-10 | BFA Floods 2024 | Burkina Faso | BFA | - | unclassified | - | not recorded by source | - | - | - | 12.25 | -1.6 | country | ifrc |
| 2024-10-12 | 2024-10-12 | Hajigabul | Azerbaijan | AZE | - | unclassified | - | not recorded by source | - | - | - | 40.15 | 47.6 | country | ifrc |
| 2024-10-13 | 2024-10-13 | Benin flood, October 2024 | Benin | BEN | - | unclassified | riverine | not recorded by source | - | - | - | 9.3 | 2.35 | country | ifrc |
| 2024-10-18 | 2024-10-20 | 2024 British Columbia floods | Canada | CAN | Southwestern British Columbia | flash | - | Atmospheric river, debris flows | 4 | - | - | 49.4 | -121.6 | area | curated |
| 2024-10-19 | 2024-10-19 | Belize potential Floods | Belize | BLZ | - | unclassified | compound | not recorded by source | - | - | - | 17.15 | -88.35 | country | ifrc |
| 2024-10-19 | 2024-10-22 | New Mexico floods, 19 October 2024 | United States | USA | Chaves, San Miguel | compound | - | Heavy rain | 2 | $510m damage | - | 33.688 | -104.625 | area | noaa |
| 2024-10-20 | 2024-10-26 | Cyclone Dana floods | India | IND | Odisha, West Bengal | compound | - | Cyclone landfall rainfall and surge | - | - | Red | 20.54 | 84.69 | gdacs | curated |
| 2024-10-29 | 2024-11-04 | 2024 Spanish floods (Valencia DANA) | Spain | ESP | Valencia, Paiporta (Barranco del Poyo) | flash | - | Cold drop (DANA); a year of rain in 8 h | 241 | EUR 10bn+ | Orange | 39.42 | -2.62 | gdacs | curated |
| 2024-11-01 | 2024-11-01 | Panama Flood | Panama | PAN | - | unclassified | - | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2024-11-03 | 2024-11-03 | Heavy rains - Costa Rica | Costa Rica | CRI | - | unclassified | - | not recorded by source | - | 4,300 affected | - | 9.65 | -84.25 | country | ifrc |
| 2024-11-04 | 2024-11-08 | Missouri floods, 4 November 2024 | United States | USA | Dent, Douglas, Howell, Oregon | compound | - | Heavy rain | 4 | $54m damage | - | 37.152 | -92.075 | area | noaa |
| 2024-11-04 | 2024-11-05 | Missouri floods, 4 November 2024 | United States | USA | Crawford, Iron, Jefferson, Reynolds | flash | - | Heavy rain | 3 | - | - | 38.213 | -90.673 | area | noaa |
| 2024-11-07 | 2024-11-12 | November 2024 Philippines floods | Philippines | PHL | Luzon, Bicol | compound | - | Four consecutive tropical cyclones | - | - | Orange | 12.75 | 122.73 | gdacs | curated |
| 2024-11-09 | 2024-11-09 | Flash Flooding | Grenada | GRD | - | unclassified | flash | not recorded by source | - | - | - | 12.15 | -61.6 | country | ifrc |
| 2024-11-10 | 2024-11-10 | Floods in Choco, La Guajira, Santander, Cundinamarca, Antioquia | Colombia | COL | - | unclassified | compound | not recorded by source | - | - | - | 4.6 | -72.95 | country | ifrc |
| 2024-11-15 | 2024-11-15 | Tormenta Tropical Sara | Guatemala | GTM | - | unclassified | compound | not recorded by source | - | - | - | 15.8 | -90.25 | country | ifrc |
| 2024-11-20 | 2024-11-30 | Cyclone Robyn floods | Indonesia | IDN | Sumatra, Java | flash | - | Tropical cyclone rainfall | 41 | 4 missing | - | -3.0 | 104.0 | area | curated |
| 2024-11-23 | 2024-11-23 | Storm Bert | United Kingdom | GBR | - | unclassified | - | not recorded by source | - | - | - | 55.35 | -3.45 | country | ifrc |
| 2024-11-24 | 2024-11-24 | TANZANIA TARIME FLOODS | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2024-11-25 | 2025-02-28 | 2024-2025 SE and South Asia floods | Malaysia; Thailand; Indonesia; Sri Lanka | MYS;THA;IDN;LKA | Kelantan, Narathiwat, Aceh | riverine | - | La Nina monsoon surge and Cyclone Fengal | 1,200+ | - | - | 5.5 | 100.5 | basin | curated |
| 2024-12-03 | 2024-12-03 | Inondations Grand-Anse decembre 2024 | Haiti | HTI | - | unclassified | - | not recorded by source | - | - | - | 19.05 | -73.05 | country | ifrc |
| 2024-12-10 | 2024-12-10 | Gabon - Floods 2024 | Gabon | GAB | - | unclassified | - | not recorded by source | - | - | - | -0.8 | 11.6 | country | ifrc |
| 2024-12-23 | 2024-12-23 | Inondations Nord-Ouest | Haiti | HTI | - | unclassified | - | not recorded by source | - | - | - | 19.05 | -73.05 | country | ifrc |
| 2025-01-01 | 2025-04-17 | 2025 Bolivia floods | Bolivia | BOL | all nine departments; Beni, La Paz | riverine | - | Prolonged anomalous wet season | 55+ | National emergency | Orange | -16.51 | -68.11 | gdacs | curated |
| 2025-01-12 | 2025-01-14 | 2025 Vale do Aco floods | Brazil | BRA | Ipatinga, Minas Gerais | flash | - | Stationary ZCAS convection | 12 | - | - | -19.47 | -42.54 | place | curated |
| 2025-01-20 | 2025-01-22 | 2025 Pekalongan flood and landslide | Indonesia | IDN | Pekalongan, Central Java | flash | - | Heavy rain, landslide onto buildings | 25 | 2 missing | - | -6.89 | 109.68 | place | curated |
| 2025-01-26 | 2025-04-30 | 2025 Queensland floods | Australia | AUS | Townsville, Ingham, western Qld | riverine | - | Slow tropical low; record Herbert River peak | 33 | 2 direct, 31 from disease outbreak | - | -19.0 | 146.4 | area | curated |
| 2025-02-05 | 2025-02-05 | Lenkaran | Azerbaijan | AZE | - | unclassified | pluvial-urban | not recorded by source | - | - | - | 40.15 | 47.6 | country | ifrc |
| 2025-02-06 | 2025-02-06 | Mtwara Floods In Tanzania | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2025-02-06 | 2025-02-06 | Viet Nam: Flood, 2025 | Viet Nam | VNM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2025-02-14 | 2025-02-14 | 2025 Floods and environmental pollution | Ecuador | ECU | - | unclassified | - | not recorded by source | - | 500,000 affected | - | -1.8 | -83.65 | country | ifrc |
| 2025-02-15 | 2025-02-17 | February 2025 North American storm complex | United States | USA | Kentucky, West Virginia, Virginia | flash | - | Storm system with tornadoes and flash flooding | 19 | - | - | 37.4 | -82.9 | area | curated |
| 2025-02-17 | 2025-02-24 | 2025 Botswana floods | Botswana | BWA | Gaborone, Francistown, Ghanzi | pluvial-urban | - | Days of severe rainfall; dams overflowed | - | Schools closed nationwide | - | -24.65 | 25.91 | area | curated |
| 2025-02-18 | 2025-02-18 | Timor Leste: Flood sEAP, 2025 | Timor-Leste | TLS | - | unclassified | - | not recorded by source | - | - | - | -8.85 | 125.7 | country | ifrc |
| 2025-03-03 | 2025-03-03 | Floodings in Jambi, Jakarta, Banten and West Java - Update #1 | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2025-03-07 | 2025-03-10 | 2025 Bahia Blanca floods | Argentina | ARG | Bahia Blanca, Buenos Aires Province | flash | - | 400 mm in 8 h, a year's rain in one day | 17 | 200+ unaccounted | - | -38.72 | -62.27 | place | curated |
| 2025-03-07 | 2025-03-07 | Floods in Maniema in Kailo territory | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2025-03-19 | 2025-03-19 | Kenya floods | Kenya | KEN | - | unclassified | - | not recorded by source | - | - | - | 0.15 | 37.9 | country | ifrc |
| 2025-03-21 | 2025-03-21 | High rainfall and strong wind | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2025-03-27 | 2025-03-30 | Texas floods, 27 March 2025 | United States | USA | Cameron, Hidalgo, Starr, Willacy | compound | - | Heavy rain | 3 | $157m damage | - | 26.261 | -97.97 | area | noaa |
| 2025-03-28 | 2025-04-17 | 2025 DR Congo floods | DR Congo | COD | Lake Tanganyika, Kinshasa | riverine | - | Heavy rains, record lake levels | - | - | Orange | -5.9 | 29.18 | gdacs | curated |
| 2025-04-03 | 2025-04-06 | Kentucky floods, 3 April 2025 | United States | USA | Adair, Anderson, Barren, Bullitt | flash | - | Heavy rain | 3 | - | - | 37.581 | -85.658 | area | noaa |
| 2025-04-12 | 2025-04-12 | Flash Flooding by Trough | Dominican Republic | DOM | - | unclassified | flash | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2025-04-23 | 2025-04-23 | Floods in the Papua Pegunungan Regency | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2025-04-28 | 2025-04-28 | Floods, landslides in urban and rural areas | Dominican Republic | DOM | - | unclassified | - | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2025-04-30 | 2025-04-30 | South Africa floods | South Africa | ZAF | - | unclassified | flash | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2025-05-01 | 2025-05-14 | May 2025 DR Congo floods | DR Congo | COD | Maniema, Kasai | riverine | - | Heavy seasonal rain | - | - | Orange | -3.27 | 27.87 | gdacs | curated |
| 2025-05-12 | 2025-05-16 | May 2025 Mid-Atlantic US flood | United States | USA | North Carolina, Virginia, Pennsylvania | flash | - | Slow-moving system | 1 | - | - | 37.5 | -79.0 | area | curated |
| 2025-05-14 | 2025-05-14 | Algeria | Algeria | DZA | - | unclassified | flash | not recorded by source | - | - | - | 28.05 | 1.7 | country | ifrc |
| 2025-05-14 | 2025-05-14 | KYELA FLOODS IN MBEYA REGION TANZANIA | Tanzania, United Republic of | TZA | - | unclassified | pluvial-urban | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2025-05-15 | 2025-05-15 | Flooding and Landslides in Rural and Urban Areas | Dominican Republic | DOM | - | unclassified | - | not recorded by source | - | - | - | 18.75 | -70.2 | country | ifrc |
| 2025-05-17 | 2025-05-17 | Severe flooding in the Metropolitan Area of Buenos Aires (AMBA) | Argentina | ARG | - | unclassified | - | not recorded by source | - | 250,000 affected | - | -38.4 | -63.6 | country | ifrc |
| 2025-05-19 | 2025-05-25 | 2025 New South Wales floods | Australia | AUS | Mid North Coast, Taree (Manning River) | riverine | - | Stationary coastal trough; record peaks | 5 | 50,000 isolated | - | -31.9 | 152.46 | area | curated |
| 2025-05-28 | 2025-05-30 | 2025 Mokwa flood | Nigeria | NGA | Mokwa, Niger State | dam-failure | - | Heavy rain, dam collapse, embankment failure | 500+ | 600+ missing; 4,000 homes lost | Orange | 9.3 | 5.05 | gdacs | curated |
| 2025-05-28 | 2025-05-28 | Floods in East Kalimantan Province | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2025-05-30 | 2025-05-30 | South West Monsson Activation | Sri Lanka | LKA | - | unclassified | - | not recorded by source | - | - | - | 7.9 | 80.75 | country | ifrc |
| 2025-06-07 | 2025-06-07 | Viet Nam flood | Viet Nam | VNM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2025-06-09 | 2025-06-18 | June 2025 South Africa floods | South Africa | ZAF | Mthatha, Eastern Cape | riverine | - | Cold front with torrential rain and snow | 103 | Thousands homeless | Orange | -31.59 | 28.79 | gdacs | curated |
| 2025-06-11 | 2025-06-12 | Texas floods, 11 June 2025 | United States | USA | Atascosa, Bexar, Comal, Gillespie | flash | - | Heavy rain | 13 | $23m damage | - | 29.675 | -98.465 | area | noaa |
| 2025-06-13 | 2025-06-18 | June 2025 DR Congo floods | DR Congo | COD | Equateur, Congo River | riverine | - | High river stage and heavy rain | - | - | Orange | -0.79 | 18.03 | gdacs | curated |
| 2025-06-14 | 2025-06-14 | West Virginia floods, 14 June 2025 | United States | USA | Ohio | flash | - | Heavy rain | 9 | $2m damage | - | 40.09 | -80.64 | place | noaa |
| 2025-06-18 | 2025-06-18 | Ocotepeque HN | Honduras | HND | - | unclassified | riverine | not recorded by source | - | - | - | 14.75 | -86.25 | country | ifrc |
| 2025-06-22 | 2025-06-22 | Floods in North Halmahera district | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2025-06-26 | 2025-07-15 | Winter 2025 New Zealand floods | New Zealand | NZL | Tasman, Nelson, Marlborough | riverine | - | Successive atmospheric rivers | 1 | - | - | -41.3 | 173.0 | area | curated |
| 2025-07-02 | 2025-07-02 | Flash Floods, 2025 | Lao People's Democratic Republic | LAO | - | unclassified | compound | not recorded by source | - | - | - | 18.25 | 103.85 | country | ifrc |
| 2025-07-03 | 2025-07-03 | Rainy Season 2025 | Colombia | COL | - | unclassified | flash | not recorded by source | - | - | - | 4.6 | -72.95 | country | ifrc |
| 2025-07-04 | 2025-07-08 | July 2025 Central Texas floods | United States | USA | Kerr County, Guadalupe River | flash | - | Mesoscale convective vortex with tropical moisture | 139+ | Camp Mystic; 117 deaths in Kerr Co. | - | 30.07 | -99.33 | place | curated |
| 2025-07-06 | 2025-07-07 | North Carolina floods, 6 July 2025 | United States | USA | Alamance, Chatham, Durham, Hoke | flash | - | Heavy rain | 6 | $38m damage | - | 35.793 | -79.21 | area | noaa |
| 2025-07-08 | 2025-07-08 | New Mexico floods, 8 July 2025 | United States | USA | Lincoln | flash | - | Heavy rain over a burn scar | 3 | 2 injured; $50m damage | - | 33.377 | -105.727 | place | noaa |
| 2025-07-12 | 2025-07-23 | 2025 Philippine monsoon floods | Philippines | PHL | Luzon, Metro Manila | pluvial-urban | - | SW monsoon enhanced by TS Wipha and Co-May | 30 | - | Orange | 8.49 | 124.66 | gdacs | curated |
| 2025-07-14 | 2025-07-17 | July 2025 Pakistan floods | Pakistan | PAK | Khyber Pakhtunkhwa, Punjab | flash | - | Monsoon cloudbursts | - | - | Orange | 33.71 | 71.27 | gdacs | curated |
| 2025-07-15 | 2025-09-21 | 2025 South Sudan floods | South Sudan | SSD | Sudd wetland, White Nile | riverine | - | Sustained high Nile flows | - | - | Orange | 9.0 | 33.0 | gdacs | curated |
| 2025-07-16 | 2025-08-20 | 2025 South Korea floods | South Korea | KOR | Sancheong, Gapyeong | flash | - | Three successive record rainfall episodes | 23 | 9 missing | - | 35.41 | 127.87 | area | curated |
| 2025-07-16 | 2025-07-16 | Heavy rainfall and flash floods | Thailand | THA | - | unclassified | flash | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2025-07-25 | 2025-07-26 | Illinois floods, 25 July 2025 | United States | USA | Cook, Du Page, Ogle, Will | compound | - | Heavy rain | - | $200m damage | - | 41.808 | -88.317 | area | noaa |
| 2025-07-27 | 2025-07-27 | Nigeria - Flood | Nigeria | NGA | - | unclassified | - | not recorded by source | - | - | - | 9.05 | 8.65 | country | ifrc |
| 2025-08-02 | 2025-08-02 | Inondations Guinee Equatoriale | Equatorial Guinea | GNQ | - | unclassified | - | not recorded by source | - | - | - | 1.15 | 8.5 | country | ifrc |
| 2025-08-05 | 2025-08-07 | 2025 Uttarakhand flash flood (Dharali) | India | IND | Dharali, Uttarkashi (Kheer Ganga) | glof | - | Cloudburst or glacial outburst; debris flow | 5+ | 100+ missing | - | 31.02 | 78.66 | place | curated |
| 2025-08-09 | 2025-08-11 | 2025 Milwaukee area floods | United States | USA | Milwaukee, Wauwatosa, Wisconsin | pluvial-urban | - | Record two-day rainfall | - | - | - | 43.05 | -88.0 | place | curated |
| 2025-08-11 | 2025-08-11 | Cape Verde - Floods 2025 | Cabo Verde | CPV | - | unclassified | flash | not recorded by source | - | 119,000 affected | - | 16.0 | -24.0 | country | ifrc |
| 2025-08-14 | 2025-08-16 | 2025 Kishtwar flash flood (Chositi) | India | IND | Kishtwar, Jammu and Kashmir | flash | - | Cloudburst over a pilgrimage route | 68 | 36 missing | - | 33.5 | 76.2 | place | curated |
| 2025-08-14 | 2025-08-26 | 2025 Pakistan monsoon floods | Pakistan | PAK | Buner, Swat, KP and Punjab | compound | - | Pre-monsoon then monsoon; flash and riverine | 1,037+ | 209+ missing | Orange | 34.0 | 71.48 | gdacs | curated |
| 2025-08-16 | 2025-10-09 | 2025 India-Pakistan floods | India; Pakistan | IND;PAK | Punjab, Himachal, J&K (Chenab, Ravi, Sutlej) | riverine | - | Extreme monsoon over mountain headwaters | - | Worst Punjab flood since 1988 | Orange | 31.37 | 76.62 | gdacs | curated |
| 2025-08-17 | 2025-08-17 | Illinois floods, 17 August 2025 | United States | USA | Cook, Du Page, Kane, Kendall | flash | - | Heavy rain | - | $288m damage | - | 41.789 | -87.934 | place | noaa |
| 2025-08-18 | 2025-08-18 | Mauritania: Floods / River Flood 2025 | Mauritania | MRT | - | unclassified | - | not recorded by source | - | - | - | 21.0 | -10.95 | country | ifrc |
| 2025-08-24 | 2025-08-24 | Flood impact from Tropical storm Kajiki | Thailand | THA | - | unclassified | compound | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2025-08-26 | 2025-08-26 | Flood impact by Tropical Storm Kajiki | Lao People's Democratic Republic | LAO | - | unclassified | compound | not recorded by source | - | - | - | 18.25 | 103.85 | country | ifrc |
| 2025-08-29 | 2025-08-29 | The Gambia 2025 Flash Flood | Gambia, Republic of The | GMB | - | unclassified | compound | not recorded by source | - | - | - | 13.45 | -15.35 | country | ifrc |
| 2025-08-30 | 2025-08-31 | 2025 Quezon City floods | Philippines | PHL | Quezon City, Metro Manila | pluvial-urban | - | Severe thunderstorms | - | - | - | 14.68 | 121.04 | place | curated |
| 2025-08-31 | 2025-10-10 | 2025 Nigeria floods | Nigeria | NGA | Sokoto, Niger, Borno | riverine | - | Seasonal rainfall | 538 | - | Orange | 13.75 | 5.66 | gdacs | curated |
| 2025-09-01 | 2025-09-01 | 2025 Multiple Floods | Sierra Leone | SLE | - | unclassified | - | not recorded by source | - | - | - | 8.5 | -11.8 | country | ifrc |
| 2025-09-10 | 2025-09-10 | Bali Floods | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2025-09-11 | 2025-09-11 | Malaysia flood, September 2025 | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2025-09-16 | 2025-09-25 | 2025 Yemen floods | Yemen | YEM | Aden, Lahij | flash | - | Heavy rainfall on arid terrain | - | - | Orange | 12.83 | 44.92 | gdacs | curated |
| 2025-09-23 | 2025-09-23 | Impact of Rakasa monsoon | Thailand | THA | - | unclassified | compound | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2025-09-23 | 2025-09-24 | Ragasa barrier-lake outburst, Hualien | Taiwan | TWN | Guangfu, Hualien (Matai'an Creek) | glof | - | Landslide-dammed lake burst during the typhoon | 18+ | - | - | 23.66 | 121.42 | place | curated |
| 2025-09-23 | 2025-09-25 | Super Typhoon Ragasa floods | China; Hong Kong; Philippines | CHN;HKG;PHL | Guangdong, Hong Kong, Luzon | compound | - | Category 5 typhoon rainfall and surge | - | - | Red | 22.35 | 114.18 | gdacs | curated |
| 2025-09-25 | 2025-10-16 | 2025 Northern Vietnam floods | Vietnam | VNM | Red River delta, Thai Nguyen, Bac Ninh | riverine | - | Cyclones Ragasa, Bualoi and Matmo in succession | - | - | - | 21.3 | 105.9 | area | curated |
| 2025-09-25 | 2025-09-27 | Arizona floods, 25 September 2025 | United States | USA | Gila, Maricopa, Pinal, Yuma | flash | - | Heavy rain | 4 | $26m damage | - | 33.433 | -111.796 | area | noaa |
| 2025-09-27 | 2025-09-27 | Impact of the storm BUALOI | Thailand | THA | - | unclassified | compound | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2025-09-28 | 2025-09-28 | Cambodia flood, September 2025 | Cambodia | KHM | - | unclassified | flash | not recorded by source | - | - | - | 12.55 | 105.0 | country | ifrc |
| 2025-09-28 | 2025-09-28 | Impact of BUALOI tropical storm | Lao People's Democratic Republic | LAO | - | unclassified | compound | not recorded by source | - | - | - | 18.25 | 103.85 | country | ifrc |
| 2025-10-03 | 2025-10-06 | 2025 Nepal floods | Nepal | NPL | Ilam, Panchthar, eastern hills | flash | - | Post-monsoon cloudbursts and landslides | 50+ | - | Orange | 26.94 | 87.92 | gdacs | curated |
| 2025-10-03 | 2025-10-03 | Egypt: Nile River Flood | Egypt | EGY | - | unclassified | - | not recorded by source | - | - | - | 26.85 | 30.75 | country | ifrc |
| 2025-10-06 | 2025-10-15 | October 2025 Mexican floods | Mexico | MEX | Veracruz, Hidalgo, Puebla | compound | - | Hurricane Priscilla and TS Raymond remnants | 84 | 17 missing; 100,000 homes | - | 20.5 | -97.5 | area | curated |
| 2025-10-07 | 2025-10-07 | Floods in the localities of Sibut and Carnot | Central African Republic | CAF | - | unclassified | - | not recorded by source | - | - | - | 6.65 | 20.95 | country | ifrc |
| 2025-10-16 | 2025-12-06 | 2025 Central Vietnam floods | Vietnam | VNM | Hue, Da Nang, Hoi An | riverine | - | Record rainfall from stacked systems | - | - | - | 16.2 | 108.1 | area | curated |
| 2025-10-25 | 2025-10-25 | Indirect effects of Hurricane Melissa | Costa Rica | CRI | - | unclassified | compound | not recorded by source | - | - | - | 9.65 | -84.25 | country | ifrc |
| 2025-10-25 | 2025-10-25 | Melissa | Panama | PAN | - | unclassified | compound | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2025-10-28 | 2025-10-31 | Hurricane Melissa | Jamaica; Cuba; Haiti | JAM;CUB;HTI | western Jamaica, Santiago de Cuba | compound | - | Category 5 landfall; rainfall, surge, landslides | 90+ | - | Orange | 20.37 | -76.43 | gdacs | curated |
| 2025-11-01 | 2025-11-01 | Flooding from tropical rainfall and river overflow | Thailand | THA | - | unclassified | compound | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2025-11-12 | 2025-11-12 | Floods in the city of Kinshasa in the Democratic Republic of Congo | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2025-11-17 | 2026-01-03 | 2025-26 Nusa Tenggara floods | Indonesia | IDN | Sumbawa, West Nusa Tenggara | riverine | - | Prolonged monsoon rainfall | - | - | Orange | -8.79 | 117.15 | gdacs | curated |
| 2025-11-17 | 2025-11-17 | Floods in Samaipata | Bolivia | BOL | - | unclassified | - | not recorded by source | - | - | - | -16.3 | -63.55 | country | ifrc |
| 2025-11-19 | 2025-11-19 | FLOOD, due to torrential rains and overflowing rivers | Congo | COG | - | unclassified | - | not recorded by source | - | - | - | -0.65 | 14.9 | country | ifrc |
| 2025-11-25 | 2025-12-12 | 2025 Southeast Asia floods (Cyclone Senyar) | Indonesia; Thailand; Malaysia | IDN;THA;MYS | North Sumatra, Aceh, Hat Yai | compound | - | Rare equatorial cyclone plus monsoon surge | 1,100-1,500 | ~512 missing; sources differ widely | Red | 13.83 | 100.57 | gdacs | curated |
| 2025-11-28 | 2025-12-05 | Cyclone Ditwah | Sri Lanka; India | LKA;IND | Sri Lanka hill country, Tamil Nadu | compound | - | Slow-moving cyclonic storm, extreme rainfall | 647 | 183 missing | Orange | 7.21 | 80.64 | gdacs | curated |
| 2025-12-01 | 2026-03-31 | 2026 Zimbabwe floods | Zimbabwe | ZWE | nationwide, 2025-26 rainy season | riverine | - | Heavy rains; rivers and streams overflowed | 100+ | - | - | -19.0 | 29.9 | area | curated |
| 2025-12-08 | 2025-12-15 | 2025 Pacific Northwest floods | United States; Canada | USA;CAN | Western Washington, Fraser Valley | riverine | - | Among the strongest atmospheric rivers on record | 2 | - | - | 48.5 | -122.3 | area | curated |
| 2025-12-10 | 2025-12-10 | Floods in the town of Boma, Kongo Central Province in the DRC | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2025-12-10 | 2025-12-10 | UPDATE FLASH FLOOD | Iraq | IRQ | - | unclassified | flash | not recorded by source | - | - | - | 33.2 | 43.65 | country | ifrc |
| 2025-12-13 | 2025-12-13 | Floods in Santa Cruz Bolivia | Bolivia | BOL | - | unclassified | - | not recorded by source | - | - | - | -16.3 | -63.55 | country | ifrc |
| 2025-12-22 | 2026-01-26 | 2025-26 Mozambique floods | Mozambique | MOZ | Limpopo and Incomati basins | riverine | - | Weeks of rain overwhelmed reservoirs | 146 | Hundreds of thousands affected | Orange | -20.16 | 34.74 | gdacs | curated |
| 2025-12-28 | 2025-12-28 | Flood in Kilosa Morogoro region | Tanzania, United Republic of | TZA | - | unclassified | - | not recorded by source | - | - | - | -6.35 | 34.9 | country | ifrc |
| 2025-12-30 | 2025-12-30 | Floods displace over 377 families in Lunda and Lumezi Districts of Eastern province in Zambia | Zambia | ZMB | - | unclassified | - | not recorded by source | - | - | - | -13.15 | 27.85 | country | ifrc |
| 2026-01-01 | 2026-03-31 | 2026 Malawi floods | Malawi | MWI | southern agricultural districts | riverine | - | Heavy rainfall | 40+ | 160,000 affected | - | -16.2 | 34.9 | area | curated |
| 2026-01-02 | 2026-01-02 | AFghanistan: Flash Floods 2026 | Afghanistan | AFG | - | unclassified | flash | not recorded by source | - | - | - | 33.95 | 67.7 | country | ifrc |
| 2026-01-06 | 2026-01-06 | Floods and snowfall | Bosnia and Herzegovina | BIH | - | unclassified | flash | not recorded by source | - | - | - | 43.9 | 17.7 | country | ifrc |
| 2026-01-09 | 2026-01-09 | East Malysia Monsoon Flood | Malaysia | MYS | - | unclassified | - | not recorded by source | - | - | - | 4.1 | 109.45 | country | ifrc |
| 2026-01-09 | 2026-01-09 | Widespread flooding affecting multiple regencies in Central Java | Indonesia | IDN | - | unclassified | - | not recorded by source | - | - | - | -2.5 | 118.0 | country | ifrc |
| 2026-01-10 | 2026-01-20 | 2026 Albanian floods | Albania | ALB | Durres, Vlore, Fier, Lezhe | riverine | - | Days of heavy rainfall | 1 | - | - | 41.5 | 19.5 | area | curated |
| 2026-01-15 | 2026-01-25 | January 2026 New Zealand storms | New Zealand | NZL | upper North Island | flash | - | Remnants of Tropical Disturbance 05F | 10 | - | - | -36.9 | 175.3 | area | curated |
| 2026-01-17 | 2026-01-17 | Limpopo and Mpumalanga Floods | South Africa | ZAF | - | unclassified | - | not recorded by source | - | - | - | -28.55 | 24.7 | country | ifrc |
| 2026-01-19 | 2026-01-20 | January 2026 Limpopo floods | Mozambique; South Africa; Zimbabwe | MOZ;ZAF;ZWE | Limpopo basin | riverine | - | Regional heavy rainfall | - | - | Orange | -23.47 | 29.4 | gdacs | curated |
| 2026-01-19 | 2026-01-19 | Tunisia | Tunisia | TUN | - | unclassified | - | not recorded by source | - | - | - | 33.9 | 9.6 | country | ifrc |
| 2026-01-20 | 2026-01-20 | Algeria: Floods and Heavy Rains | Algeria | DZA | - | unclassified | flash | not recorded by source | - | - | - | 28.05 | 1.7 | country | ifrc |
| 2026-01-21 | 2026-01-21 | Floods_21/01/2026 | Greece | GRC | - | unclassified | - | not recorded by source | - | - | - | 38.3 | 23.8 | country | ifrc |
| 2026-01-29 | 2026-01-29 | Inondations à Ksar El Kébir (Province de Larache) | Morocco | MAR | - | unclassified | - | not recorded by source | - | - | - | 31.8 | -7.05 | country | ifrc |
| 2026-01-29 | 2026-01-29 | Storm Leonardo | Spain | ESP | - | unclassified | - | not recorded by source | - | - | - | 39.9 | -2.5 | country | ifrc |
| 2026-02-01 | 2026-04-30 | 2026 Angola floods | Angola | AGO | Cunene, Benguela, Luanda | compound | - | Heavy rainfall across several provinces | 71 | 1,956 displaced | - | -12.0 | 14.0 | area | curated |
| 2026-02-03 | 2026-03-31 | 2026 Acre floods | Brazil | BRA | Rio Branco, Acre River | riverine | - | Prolonged Amazonian wet season | - | - | Orange | -9.05 | -70.53 | gdacs | curated |
| 2026-02-04 | 2026-02-04 | 2026 Big Rivers Flooding | Australia | AUS | - | unclassified | - | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2026-02-10 | 2026-02-20 | February 2026 New Zealand storms | New Zealand | NZL | Manawatu, Tararua, Banks Peninsula | flash | - | Wet weather system, heavy rain and slips | 1 | - | - | -40.3 | 175.6 | area | curated |
| 2026-02-11 | 2026-03-05 | 2026 DR Congo floods | DR Congo | COD | North Kivu, Lake Edward | riverine | - | Heavy seasonal rainfall | - | - | Orange | -0.56 | 28.71 | gdacs | curated |
| 2026-02-14 | 2026-02-14 | Flash floods North Macedonia 2026 | North Macedonia | MKD | - | unclassified | riverine | not recorded by source | - | - | - | 41.6 | 21.75 | country | ifrc |
| 2026-02-15 | 2026-02-28 | 2026 Zona da Mata floods | Brazil | BRA | Zona da Mata, Minas Gerais | flash | - | Extreme precipitation, landslides | 73 | Deadliest in Brazil since 2024 | - | -21.76 | -43.35 | area | curated |
| 2026-02-22 | 2026-02-22 | PER: SITUATIONAL REPORT ON RAINFALL IN TUMBES AND PIURA | Peru | PER | - | unclassified | - | not recorded by source | - | - | - | -9.15 | -75.0 | country | ifrc |
| 2026-03-01 | 2026-05-31 | 2026 Kenya floods | Kenya | KEN | Nairobi, central Kenya | pluvial-urban | - | Intense overnight rain; rivers overflowed | 112 | - | - | -1.29 | 36.82 | area | curated |
| 2026-03-01 | 2026-03-31 | 2026 Oman floods | Oman | OMN | northern governorates | flash | - | Heavy rainfall on wadis | 10 | 1 missing | - | 23.4 | 57.8 | area | curated |
| 2026-03-01 | 2026-03-31 | March 2026 Hawaii floods | United States | USA | Hawaii (statewide) | flash | - | Two successive Kona storms | 0 | USD 1bn+ | - | 20.8 | -156.5 | area | curated |
| 2026-03-04 | 2026-03-09 | Indiana floods, 4 March 2026 | United States | USA | Bartholomew, Jackson, Lawrence, Martin | riverine | - | Heavy rain | 4 | - | - | 38.9 | -86.255 | place | noaa |
| 2026-03-09 | 2026-03-11 | March 2026 Ethiopia floods | Ethiopia | ETH | Southern Nations, Omo basin | riverine | - | Belg season rainfall | - | - | Orange | 6.17 | 37.26 | gdacs | curated |
| 2026-03-10 | 2026-03-10 | QLD Central Coast Flood | Australia | AUS | - | unclassified | riverine | not recorded by source | - | - | - | -26.55 | 133.45 | country | ifrc |
| 2026-03-11 | 2026-03-11 | Tucumán | Argentina | ARG | - | unclassified | pluvial-urban | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |
| 2026-03-14 | 2026-03-14 | Al-Khabur River Floods, Al-Hasakah – 2026 | Syrian Arab Republic | SYR | - | unclassified | riverine | not recorded by source | - | - | - | 34.85 | 39.0 | country | ifrc |
| 2026-03-23 | 2026-03-23 | TLS: Oecusse-Flood | Timor-Leste | TLS | - | unclassified | - | not recorded by source | - | - | - | -8.85 | 125.7 | country | ifrc |
| 2026-03-24 | 2026-03-24 | Floods in Kindu City, Manième Province | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-03-25 | 2026-04-14 | 2026 Afghanistan floods | Afghanistan | AFG | Helmand, Farah | flash | - | Spring rains on bare catchments | - | - | Orange | 32.1 | 63.95 | gdacs | curated |
| 2026-03-25 | 2026-03-25 | Floods in Bukama Territory, Haut Lomami Province | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-03-27 | 2026-03-29 | 2026 Dagestan flood | Russia | RUS | Makhachkala, coastal Dagestan | flash | - | Anomalous rainfall and landslides | 7 | Largest in the region in 100 yr | - | 42.98 | 47.5 | place | curated |
| 2026-04-03 | 2026-04-30 | Michigan floods, 3 April 2026 | United States | USA | Alcona, Alpena, Antrim, Arenac | snowmelt | - | Heavy rain on snowpack | - | $446m damage | - | 44.882 | -84.879 | area | noaa |
| 2026-04-05 | 2026-04-05 | Floods in Kahele Territory, South Kivu Province, Democratic Republic of Congo | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-04-07 | 2026-04-07 | Floods in the town of Kindu, Maniema province in the DRC | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-04-15 | 2026-04-15 | Floods in the province of Tshopo in the Democratic Republic of Congo | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-04-21 | 2026-04-21 | Floods due to overflow of the Pilcomayo River – Paraguayan Chaco | Paraguay | PRY | - | unclassified | - | not recorded by source | - | - | - | -23.45 | -58.45 | country | ifrc |
| 2026-04-28 | 2026-04-28 | Mudsilides - Situational report: №. 1 | Kyrgyzstan | KGZ | - | unclassified | - | not recorded by source | - | - | - | 41.2 | 74.75 | country | ifrc |
| 2026-05-01 | 2026-05-01 | Floods in the town of Uvira, South Kivu province in the Democratic Republic of Congo | Democratic Republic of Congo | COD | - | unclassified | flash | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-05-01 | 2026-05-01 | flooding and mudflows in Kulob City | Tajikistan | TJK | - | unclassified | - | not recorded by source | - | - | - | 38.85 | 71.25 | country | ifrc |
| 2026-05-11 | 2026-05-11 | Floods - Bukedea District - Kamutur Subcounty | Uganda | UGA | - | unclassified | - | not recorded by source | - | - | - | 1.4 | 32.3 | country | ifrc |
| 2026-05-12 | 2026-05-12 | Early Action for Flood in Manufahi - TLS | Timor-Leste | TLS | - | unclassified | flash | not recorded by source | - | - | - | -8.85 | 125.7 | country | ifrc |
| 2026-05-22 | 2026-05-22 | Floods in Moldova May-June 2026 | Moldova, Republic of | MDA | - | unclassified | - | not recorded by source | - | - | - | 46.95 | 28.4 | country | ifrc |
| 2026-05-23 | 2026-05-23 | Flood Response-Covalima | Timor-Leste | TLS | - | unclassified | - | not recorded by source | - | - | - | -8.85 | 125.7 | country | ifrc |
| 2026-05-25 | 2026-05-25 | Afghanistan Flash Floods- May-2026 | Afghanistan | AFG | - | unclassified | flash | not recorded by source | - | - | - | 33.95 | 67.7 | country | ifrc |
| 2026-06-01 | 2026-09-30 | 2026 Chittagong floods | Bangladesh | BGD | Satkania, Banshkhali, Cox's Bazar | compound | - | Monsoon rain plus upstream hill torrents | 50+ | 800,000+ affected | - | 22.1 | 92.0 | area | curated |
| 2026-06-06 | 2026-07-14 | June 2026 northwest China floods | China | CHN | Gansu, upper Yellow River | riverine | - | Heavy early-season rainfall | - | - | Orange | 35.7 | 103.28 | gdacs | curated |
| 2026-06-13 | 2026-06-14 | Missouri floods, 13 June 2026 | United States | USA | Barry, Barton, Dallas, Douglas | compound | - | Heavy rain | 5 | 1 injured | - | 37.35 | -93.331 | area | noaa |
| 2026-06-25 | 2026-06-30 | 2026 Ghana floods | Ghana | GHA | Accra, Weija, Spintex | pluvial-urban | - | Intense rain on a choked drainage network | - | - | - | 5.6 | -0.19 | place | curated |
| 2026-06-27 | 2026-06-27 | Heavy Rain and Floods in Samegrelo and Zemo Svaneti Region | Georgia | GEO | - | unclassified | - | not recorded by source | - | - | - | 42.3 | 43.3 | country | ifrc |
| 2026-06-27 | 2026-06-28 | Kentucky floods, 27 June 2026 | United States | USA | Barren, Bullitt, Butler, Clinton | flash | - | Heavy rain | 5 | 1 injured | - | 37.597 | -85.433 | area | noaa |
| 2026-06-29 | 2026-06-29 | Benin flood, June 2026 | Benin | BEN | - | unclassified | - | not recorded by source | - | - | - | 9.3 | 2.35 | country | ifrc |
| 2026-07-01 | 2026-07-01 | Flooding Caused by Heavy Rainfall | Lao People's Democratic Republic | LAO | - | unclassified | compound | not recorded by source | - | - | - | 18.25 | 103.85 | country | ifrc |
| 2026-07-01 | 2026-07-01 | Typhoon No. 1 (Maysak) and Floods | Viet Nam | VNM | - | unclassified | compound | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2026-07-01 | 2026-07-01 | Windstorm and Flooding caused by Typhoon Maysak | Thailand | THA | - | unclassified | compound | not recorded by source | - | - | - | 13.05 | 101.5 | country | ifrc |
| 2026-07-02 | 2026-07-02 | Rise in the levels of the Paraná River due to the opening of Itaipu gates | Paraguay | PRY | - | unclassified | - | not recorded by source | - | - | - | -23.45 | -58.45 | country | ifrc |
| 2026-07-03 | 2026-07-03 | PAN: Flood -07-2026 Caused by heavy rains | Panama | PAN | - | unclassified | - | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2026-07-11 | 2026-07-11 | TJK: Flood and Mudflow Ayni district | Tajikistan | TJK | - | unclassified | flash | not recorded by source | - | - | - | 38.85 | 71.25 | country | ifrc |
| 2026-07-13 | 2026-07-25 | Texas floods, 13 July 2026 | United States | USA | Bandera, Bexar, Blanco, Comal | flash | - | Heavy rain | 3 | $172m damage | - | 29.772 | -99.202 | area | noaa |
| 2026-07-16 | 2026-07-16 | Heavy Rainfall, Flash Floods and Landslides in Northern Viet Nam | Viet Nam | VNM | - | unclassified | flash | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2026-07-17 | 2026-07-22 | Utah floods, 17 July 2026 | United States | USA | Beaver, Emery, Iron, Kane | flash | - | Heavy rain over a burn scar | 5 | 5 injured; $26m damage | - | 38.053 | -112.369 | area | noaa |
| 2026-07-19 | 2026-08-10 | 2026 Assam floods | India | IND | Sivasagar, Jorhat, Golaghat; Nagaland | compound | - | Cloudburst over Mon district plus monsoon surge | 100+ | 700,000+ displaced | - | 26.8 | 94.3 | area | curated |
| 2026-07-20 | 2026-07-20 | Afghanistan: Nuristan Flood, 2026 | Afghanistan | AFG | - | unclassified | flash | not recorded by source | - | - | - | 33.95 | 67.7 | country | ifrc |
| 2026-07-25 | 2026-07-31 | July 2026 Yangtze floods | China | CHN | Hubei, Three Gorges reach | riverine | - | Record meiyu rainfall | - | - | Red | 30.83 | 110.97 | gdacs | curated |
| 2026-07-31 | 2026-09-27 | 2026 Sichuan-Chongqing floods | China | CHN | Sichuan basin, Jialing River | riverine | - | Prolonged summer rainfall | - | - | Orange | 31.3 | 108.48 | gdacs | curated |
| 2026-08-01 | 2026-08-01 | Urban flood | Mongolia | MNG | - | unclassified | compound | not recorded by source | - | - | - | 46.85 | 103.8 | country | ifrc |
| 2026-08-04 | 2026-08-04 | Uruguay River Flood | Uruguay | URY | - | unclassified | - | not recorded by source | - | - | - | -32.5 | -55.8 | country | ifrc |
| 2026-08-09 | 2026-10-07 | 2026 Tamil Nadu floods | India | IND | Cauvery delta, central Tamil Nadu | riverine | - | Sustained monsoon rainfall | - | - | Orange | 11.33 | 78.61 | gdacs | curated |
| 2026-08-11 | 2026-08-20 | 2026 Indiana floods | United States | USA | central and southern Indiana, Ohio, Kentucky | flash | - | Repeated rounds of thunderstorms | 7+ | - | - | 39.3 | -86.1 | area | curated |
| 2026-08-13 | 2026-08-18 | 2026 Chiba flood | Japan | JPN | Chiba Prefecture, Kanto | flash | - | Record torrential rainband | 13+ | 30 injured | - | 35.5 | 140.2 | place | curated |
| 2026-08-14 | 2026-08-14 | Nigeria: Flood – Lafia, Nasarawa State | Nigeria | NGA | - | unclassified | pluvial-urban | not recorded by source | - | - | - | 9.05 | 8.65 | country | ifrc |
| 2026-08-15 | 2026-08-15 | Floods due to the passage of Tropical Waves | Costa Rica | CRI | - | unclassified | - | not recorded by source | - | - | - | 9.65 | -84.25 | country | ifrc |
| 2026-08-15 | 2026-08-16 | Hawaii floods, 15 August 2026 | United States | USA | Hawaii, Honolulu, Kauai, Maui | compound | - | Tropical system rainfall | 2 | 1 injured; $140m damage | - | 21.174 | -157.35 | area | noaa |
| 2026-08-16 | 2026-08-16 | Bocas del Toro Floods | Panama | PAN | - | unclassified | - | not recorded by source | - | - | - | 8.45 | -80.1 | country | ifrc |
| 2026-08-17 | 2026-08-17 | Flood – Ondo State, Nigeria | Nigeria | NGA | - | unclassified | compound | not recorded by source | - | - | - | 9.05 | 8.65 | country | ifrc |
| 2026-08-19 | 2026-08-19 | Liberia : Floods - 08-2026 | Liberia | LBR | - | unclassified | riverine | not recorded by source | - | - | - | 6.45 | -9.4 | country | ifrc |
| 2026-08-22 | 2026-08-26 | August 2026 Fujian floods | China | CHN | Longyan, Fujian | riverine | - | Typhoon-season rainfall | - | - | Orange | 25.08 | 117.01 | gdacs | curated |
| 2026-08-26 | 2026-09-10 | 2026 Nepal-Tibet floods | Nepal; China | NPL;CHN | Trishuli and Bhotekoshi, Rasuwa; Gyirong | glof | - | Ice-rock collapse dammed then burst a river | 1,498+ | 5,804+ missing; 9,287 injured | Red | 27.3 | 85.36 | gdacs | curated |
| 2026-08-29 | 2026-08-30 | 2026 Grand Canyon flood | United States | USA | Bright Angel Creek, Arizona | flash | - | Monsoon rainfall in a confined canyon | 3 | 82 rescued; biggest since 1966 | - | 36.1 | -112.09 | place | curated |
| 2026-08-29 | 2026-08-29 | PHL: Enhanced by Southwest Monsoon (Habagat) | Philippines | PHL | - | unclassified | compound | not recorded by source | - | - | - | 12.85 | 121.75 | country | ifrc |
| 2026-09-21 | 2026-09-21 | Heavy rainfall | Viet Nam | VNM | - | unclassified | - | not recorded by source | - | - | - | 15.8 | 105.8 | country | ifrc |
| 2026-09-26 | 2026-10-05 | 2026 Bangkok floods | Thailand | THA | Bangkok, Chao Phraya delta | pluvial-urban | - | 300+ mm in 48 h from a tropical depression | 40 | Disaster emergency declared | - | 13.75 | 100.52 | place | curated |
| 2026-09-27 | 2026-09-27 | Floods in Luiza territory, Kasai Central province (DRC) | Democratic Republic of Congo | COD | - | unclassified | - | not recorded by source | - | - | - | -4.05 | 21.75 | country | ifrc |
| 2026-10-05 | 2026-10-05 | FLOOD IN SENEGAL | Senegal | SEN | - | unclassified | - | not recorded by source | - | - | - | 14.5 | -14.45 | country | ifrc |
| 2026-10-05 | 2026-10-05 | Heavy rainfall caused flooding | Cambodia | KHM | - | unclassified | - | not recorded by source | - | - | - | 12.55 | 105.0 | country | ifrc |
| 2026-10-07 | 2026-10-07 | ENSO FLOODS 2026 | Ecuador | ECU | - | unclassified | - | not recorded by source | - | - | - | -1.8 | -83.65 | country | ifrc |
| 2026-10-07 | 2026-10-07 | Flooding due to flooding of the Paraná River | Paraguay | PRY | - | unclassified | - | not recorded by source | - | - | - | -23.45 | -58.45 | country | ifrc |
| 2026-10-14 | 2026-10-14 | Marmara Region | Türkiye | TUR | - | unclassified | flash | not recorded by source | - | - | - | 39.0 | 35.25 | country | ifrc |
| 2026-10-20 | 2026-10-20 | Inondations et crue à Adjohoun, Dangbo et Zogbodomey | Benin | BEN | - | unclassified | - | not recorded by source | - | - | - | 9.3 | 2.35 | country | ifrc |
| 2026-10-21 | 2026-10-21 | Floods La Plata Basin (NEA and Litoral) | Argentina | ARG | - | unclassified | - | not recorded by source | - | - | - | -38.4 | -63.6 | country | ifrc |

## Aggregates (overlap the table above; do not sum)

| Start | End | Series | Scope | Reported toll |
|---|---|---|---|---|
| 2022-01-01 | 2022-12-31 | 2022 Africa floods (aggregate) | Africa, 20+ countries | 2,177 deaths; Nigeria worst affected |
| 2022-01-01 | 2022-10-31 | 2022 South Asian floods (aggregate) | Afghanistan, Bangladesh, India, Nepal, Pakistan, Sri Lanka | 4,725 deaths; deadliest since 2020 |
| 2022-01-01 | 2022-12-31 | 2022 Brazil floods and landslides (aggregate) | Brazil | 365 deaths |
| 2023-02-01 | 2023-12-31 | 2023 Africa floods (aggregate) | Africa, 15 countries | 2,683 deaths; 2,658 missing (Derna dominates) |
| 2023-03-01 | 2023-12-31 | 2023 South Asian floods (aggregate) | South Asia | 2,309 deaths; 135 missing |
| 2024-01-01 | 2025-02-28 | 2024 European floods (aggregate) | Europe, 10+ countries | 337+ deaths; Valencia and Storm Boris dominate |
| 2025-01-01 | 2025-12-31 | 2025 Africa floods (aggregate) | Africa | Hundreds of deaths; Mokwa and Eastern Cape dominate |
