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

df = pd.read_csv("assets/merged_dataset.csv", parse_dates=["date"])
df = df.rename(columns={v: k for k, v in COLS.items()})
df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
DATES = sorted(df["date"].unique())
ts = [d.timestamp() for d in DATES]

food = df[["date", "month"] + DATASETS["commodities"]].drop_duplicates().dropna()
fx = df[["date", "month"] + DATASETS["fx"]].drop_duplicates().dropna()
events = df[["date", "month"] + DATASETS["event"]].drop_duplicates().dropna()
pfts = df[["date", "month"] + DATASETS["pfts"]].drop_duplicates().dropna()

# ------------------------------------------------------------------ Cache geodata to reduce loading time
geofile = "assets/oblasts.geojson"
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

# ------------------------------------------------------------------ Market and Oblast Dictionary for map
OBLASTS = [f["properties"]["name"] for f in GEO["features"]]
MARKET = ['Cherkasy', 'Chernihiv', 'Chernivtsi', 'Crimea', 'Dnipropetrovsk',
       'Donetsk', 'Ivano-Frankivsk', 'Kharkiv', 'Kherson', 'Khmelnytskiy',
       'Kirovohrad', 'Kyiv', 'Kyiv city', 'Luhansk', 'Lviv', 'Mykolaiv',
       'Odesa', 'Poltava', 'Rivne', 'Sumy', 'Ternopyl', 'Vinnytsya',
       'Volyn', 'Zakarpattya', 'Zaporizhzhya', 'Zhytomyr',
       'm. Sevastopol']

MAROBS = {m: o for m, o in zip(MARKET, OBLASTS)}


# ------------------------------------------------------------------ HELPERS
def aggregate(food, group = "date"):
    g = food.groupby(group).agg(com_price=("com_price", "mean"), com_usdprice=("com_usdprice", "mean")).reset_index()
    p0, f0 = g["com_price"].iloc[0], g["com_usdprice"].iloc[0]
    g["idx_uah"] = g["com_price"] / p0 * 100
    g["idx_usd"] = g["com_usdprice"] / f0 * 100
    return g

def in_range(df, rng):
    if rng == [] :
        return df

    dateRange = [pd.to_datetime(d, unit="s").to_datetime64() for d in rng]
    return df[df["date"].between(dateRange[0], dateRange[1])]

def filter_food(rng, oblast, cat, item):
    d = in_range(food, rng)
    # filter oblasts
    if oblast != "All":
        d = d[d["oblast"].isin(oblast)]
    # filter categories
    if cat != "All":
        d = d[d["category"].isin(cat)]
    # filter items in each category selected
    if item != "All":
        d = d[d["item"].isin(item)]
    return d

@dataclass
class Subset:
    food: pd.DataFrame
    fx: pd.DataFrame
    pfts: pd.DataFrame
    events: pd.DataFrame

def get_subset(rng = [], oblast = "All", cat = "All", item = "All"):
    return Subset(
        food=filter_food(rng, oblast, cat, item),
        fx=in_range(fx, rng),
        pfts=in_range(pfts, rng),
        events=in_range(events, rng),
    )