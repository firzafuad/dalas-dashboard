from pathlib import Path
from dataclasses import dataclass
import pandas as pd
import osmnx as ox
import json

# ------------------------------------------------------------------ DATA
COLS = dict(
    oblast="admin1", # admin1
    item="commodity", # commodity item
    item_id="commodity_id",
    lat="latitude",
    lon="longitude"
)

DATASETS = {
    "commodities" : ["oblast","market","market_id","lat","lon","category","item","item_id","unit","com_price","com_usdprice"],
    "fx" : ["fx_price","fx_open","fx_high","fx_low","fx_change"],
    "event": ["event"],
    "pfts" : ["pfts_index","previous_pfts_index","variation","max_52_weeks_index","max_52_weeks_index_date","min_52_weeks_index","min_52_weeks_index_date"]
}

df = pd.read_csv("data/merged_dataset.csv", parse_dates=["date"])
df = df.rename(columns={v: k for k, v in COLS.items()})
df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
MONTHS = sorted(df["month"].unique())

food = df[["date", "month"] + DATASETS["commodities"]].drop_duplicates().dropna()
fx = df[["date", "month"] + DATASETS["fx"]].drop_duplicates().dropna()
events = df[["date", "month"] + DATASETS["event"]].drop_duplicates().dropna()
pfts = df[["date", "month"] + DATASETS["pfts"]].drop_duplicates().dropna()

# Cache geodata to reduce loading time
geofile = "data/oblasts.geojson"
geojs = Path(geofile)
if not geojs.is_file() :
    rec_oblasts = ['Cherkasy', 'Chernihiv', 'Chernivtsi', 'Autonomous Republic of Crimea', 'Dnipropetrovsk',
       'Donetsk', 'Ivano-Frankivsk', 'Kharkiv', 'Kherson', 'Khmelnytskyi',
       'Kirovohrad', 'Kyiv Oblast', 'Kyiv', 'Luhansk', 'Lviv', 'Mykolaiv', 'Odesa Oblast', 'Poltava', 'Rivne', 'Sumy',
       'Ternopil', 'Vinnytsya', 'Volyn', 'Zakarpattya', 'Zaporizhzhya',
       'Zhytomyr', 'Sevastopol']
    gdf = ox.geocode_to_gdf([{"state": o} for o in rec_oblasts])
    gdf["geometry"] = gdf.simplify(0.01)    # raw OSM borders are very heavy
    gdf.to_file(geofile, driver="GeoJSON")
with open(geofile, encoding="utf-8") as f:
    GEO = json.load(f)

# Market and Oblast Dictionary for map
OBLASTS = [f["properties"]["name"] for f in GEO["features"]]
MARKET = ['Cherkasy', 'Chernihiv', 'Chernivtsi', 'Crimea', 'Dnipropetrovsk',
       'Donetsk', 'Ivano-Frankivsk', 'Kharkiv', 'Kherson', 'Khmelnytskiy',
       'Kirovohrad', 'Kyiv', 'Kyiv city', 'Luhansk', 'Lviv', 'Mykolaiv',
       'Odesa', 'Poltava', 'Rivne', 'Sumy', 'Ternopyl', 'Vinnytsya',
       'Volyn', 'Zakarpattya', 'Zaporizhzhya', 'Zhytomyr',
       'm. Sevastopol']

MAROBS = {m: o for m, o in zip(MARKET, OBLASTS)}

# MILESTONES : Important events
MILESTONES = [
    { "ym": '2022-02', "shortLabel": 'Full-Scale Invasion', "category": 'Military', "desc": 'Russian invasion begins; PFTS trading suspended; NBU pegs UAH at 29.25.', "fx": 29.25, "pfts": 519.2 },
    { "ym": '2022-03', "shortLabel": 'Kherson Occupation', "category": 'Territorial', "desc": 'Russian troops seize Kherson and establish land bridge to Crimea.', "fx": 29.25, "pfts": 519.2 },
    { "ym": '2022-05', "shortLabel": 'Azovstal Surrender', "category": 'Military', "desc": 'Mariupol garrison ceases resistance; complete maritime blockade of Azov Sea.', "fx": 29.25, "pfts": 519.2 },
    { "ym": '2022-05', "shortLabel": 'Azovstal Surrender', "category": 'Military', "desc": 'Mariupol garrison ceases resistance; complete maritime blockade of Azov Sea.', "fx": 29.25, "pfts": 519.2 },
    { "ym": '2022-07', "shortLabel": 'NBU FX Devaluation', "category": 'Monetary', "desc": 'National Bank of Ukraine adjusts official rate to 36.57 UAH/USD.', "fx": 36.57, "pfts": 514.5 },
    { "ym": '2022-07', "shortLabel": 'NBU FX Devaluation', "category": 'Monetary', "desc": 'National Bank of Ukraine adjusts official rate to 36.57 UAH/USD.', "fx": 36.57, "pfts": 514.5 },
    { "ym": '2022-07', "shortLabel": 'Black Sea Grain Deal', "category": 'Logistics', "desc": 'UN and Turkey broker safe maritime export corridors for Ukrainian agricultural commodities.', "fx": 36.57, "pfts": 514.5 },
    { "ym": '2022-07', "shortLabel": 'Black Sea Grain Deal', "category": 'Logistics', "desc": 'UN and Turkey broker safe maritime export corridors for Ukrainian agricultural commodities.', "fx": 36.57, "pfts": 514.5 },
    { "ym": '2022-09', "shortLabel": 'Kharkiv Counteroffensive', "category": 'Military', "desc": 'Rapid Ukrainian advance liberates key logistics hubs in Kharkiv Oblast.', "fx": 36.6, "pfts": 508.4 },
    { "ym": '2022-09', "shortLabel": 'Kharkiv Counteroffensive', "category": 'Military', "desc": 'Rapid Ukrainian advance liberates key logistics hubs in Kharkiv Oblast.', "fx": 36.6, "pfts": 508.4 },
    { "ym": '2022-11', "shortLabel": 'Kherson Liberation', "category": 'Territorial', "desc": 'Ukrainian forces retake Kherson city on the right bank of the Dnipro River.', "fx": 36.6, "pfts": 507.1 },
    { "ym": '2022-11', "shortLabel": 'Kherson Liberation', "category": 'Territorial', "desc": 'Ukrainian forces retake Kherson city on the right bank of the Dnipro River.', "fx": 36.6, "pfts": 507.1 },
    { "ym": '2022-11', "shortLabel": 'Grid Infrastructure Strikes', "category": 'Energy', "desc": 'Systematic missile campaigns target Ukrainian power grids, spiking cold-chain and fuel costs.', "fx": 36.6, "pfts": 507.1 },
    { "ym": '2022-11', "shortLabel": 'Grid Infrastructure Strikes', "category": 'Energy', "desc": 'Systematic missile campaigns target Ukrainian power grids, spiking cold-chain and fuel costs.', "fx": 36.6, "pfts": 507.1 },
    { "ym": '2023-02', "shortLabel": 'EU-Ukraine Summit', "category": 'Policy', "desc": 'Integration talks accelerate; EU financial assistance packages formalized.', "fx": 36.6, "pfts": 504.8 },
    { "ym": '2023-02', "shortLabel": 'EU-Ukraine Summit', "category": 'Policy', "desc": 'Integration talks accelerate; EU financial assistance packages formalized.', "fx": 36.6, "pfts": 504.8 },
    { "ym": '2023-05', "shortLabel": 'Bakhmut Battle Peak', "category": 'Military', "desc": 'Intense attrition in the east; heavy disruption of regional transport corridors.', "fx": 36.6, "pfts": 502.2 },
    { "ym": '2023-05', "shortLabel": 'Bakhmut Battle Peak', "category": 'Military', "desc": 'Intense attrition in the east; heavy disruption of regional transport corridors.', "fx": 36.6, "pfts": 502.2 },
    { "ym": '2023-07', "shortLabel": 'Grain Deal Termination', "category": 'Logistics', "desc": 'Russia exits Grain Initiative; Danube ports and EU rail solidarity lanes absorb export flows.', "fx": 36.6, "pfts": 499.5 },
    { "ym": '2023-07', "shortLabel": 'Grain Deal Termination', "category": 'Logistics', "desc": 'Russia exits Grain Initiative; Danube ports and EU rail solidarity lanes absorb export flows.', "fx": 36.6, "pfts": 499.5 },
    { "ym": '2023-10', "shortLabel": 'Managed Flexibility Regime', "category": 'Monetary', "desc": 'NBU abandons fixed peg; transition to flexible exchange rate regime initiated.', "fx": 36.6, "pfts": 496.8 },
    { "ym": '2023-10', "shortLabel": 'Managed Flexibility Regime', "category": 'Monetary', "desc": 'NBU abandons fixed peg; transition to flexible exchange rate regime initiated.', "fx": 36.6, "pfts": 496.8 },
    { "ym": '2023-12', "shortLabel": 'EU Accession Talks Open', "category": 'Policy', "desc": 'European Council decides to open accession negotiations with Ukraine.', "fx": 37.5, "pfts": 494.2 },
    { "ym": '2023-12', "shortLabel": 'EU Accession Talks Open', "category": 'Policy', "desc": 'European Council decides to open accession negotiations with Ukraine.', "fx": 37.5, "pfts": 494.2 },
    { "ym": '2024-03', "shortLabel": 'Expanded Black Sea Corridor', "category": 'Logistics', "desc": 'Ukrainian unilateral maritime corridor reaches pre-war export volumes.', "fx": 38.9, "pfts": 491.5 },
    { "ym": '2024-03', "shortLabel": 'Expanded Black Sea Corridor', "category": 'Logistics', "desc": 'Ukrainian unilateral maritime corridor reaches pre-war export volumes.', "fx": 38.9, "pfts": 491.5 },
    { "ym": '2024-06', "shortLabel": 'Summer Energy Deficit', "category": 'Energy', "desc": 'Generation capacity losses result in rolling blackouts affecting food processing and cold storage.', "fx": 40.5, "pfts": 488.9 },
    { "ym": '2024-06', "shortLabel": 'Summer Energy Deficit', "category": 'Energy', "desc": 'Generation capacity losses result in rolling blackouts affecting food processing and cold storage.', "fx": 40.5, "pfts": 488.9 },
    { "ym": '2024-09', "shortLabel": 'Macroeconomic Resilience', "category": 'Monetary', "desc": 'Inflation stabilizes around 7-8%; FX reserves remain robust above $40B.', "fx": 41.2, "pfts": 486.4 },
    { "ym": '2024-09', "shortLabel": 'Macroeconomic Resilience', "category": 'Monetary', "desc": 'Inflation stabilizes around 7-8%; FX reserves remain robust above $40B.', "fx": 41.2, "pfts": 486.4 },
    { "ym": '2025-02', "shortLabel": '3-Year Conflict Milestone', "category": 'Policy', "desc": 'Institutional adaptation, fiscal decentralization, and sustained international financial support.', "fx": 41.8, "pfts": 483.1 },
    { "ym": '2025-02', "shortLabel": '3-Year Conflict Milestone', "category": 'Policy', "desc": 'Institutional adaptation, fiscal decentralization, and sustained international financial support.', "fx": 41.8, "pfts": 483.1 },
    { "ym": '2025-07', "shortLabel": 'Harvest & Corridor Stability', "category": 'Logistics', "desc": 'Agricultural yields meet domestic needs despite frontline supply chain frictions.', "fx": 42.0, "pfts": 480.5 },
    { "ym": '2025-11', "shortLabel": 'Fiscal Stabilization Phase', "category": 'Monetary', "desc": 'USD/UAH trades steadily around 41.5-42.2; foreign direct assistance maintains budget balance.', "fx": 42.1, "pfts": 478.2 },
    { "ym": '2026-10', "shortLabel": '2026 Baseline Outlook', "category": 'Policy', "desc": 'Long-term structural economic adaptation, currency stabilization, and EU alignment.', "fx": 42.15, "pfts": 476.0 }
]
MILESTONES = [(pd.Timestamp(m["ym"]), m["shortLabel"], m["category"], m["desc"], m["fx"], m["pfts"]) for m in MILESTONES]

# ------------------------------------------------------------------ HELPERS
def monthly(food):
    g = food.groupby("month").agg(com_price=("com_price", "mean"), com_usdprice=("com_usdprice", "mean")).reset_index()
    p0, f0 = g["com_price"].iloc[0], g["com_usdprice"].iloc[0]
    g["idx_uah"] = g["com_price"] / p0 * 100
    g["idx_usd"] = g["com_usdprice"] / f0 * 100
    return g

def in_range(df, rng):
    start = MONTHS[rng[0]]
    end = MONTHS[rng[1]] + pd.offsets.MonthEnd(0)

    return df[df["date"].between(start, end)]

def filter_food(rng, oblast, cat, item):
    d = in_range(food, rng)
    if oblast != "All":
        d = d[d["oblast"] == oblast]
    if cat != "All":
        d = d[d["category"] == cat]
    if item != "All":
        d = d[d["item"] == item]
    return d

@dataclass
class Subset:
    food: pd.DataFrame
    fx: pd.DataFrame
    pfts: pd.DataFrame
    events: pd.DataFrame

def get_subset(rng, oblast, cat, item):
    return Subset(
        food=filter_food(rng, oblast, cat, item),
        fx=in_range(fx, rng),
        pfts=in_range(pfts, rng),
        events=in_range(events, rng),
    )