import plotly.graph_objects as go
import plotly.express as px

from theme import C
from data import GEO, MAROBS

def build(fig, d) :
    food = d.food
    t0, t1 = food["month"].min(), food["month"].max()

    a = (food.groupby(["market", "lat", "lon", "month"])["com_price"]
       .mean().reset_index().sort_values("month"))

    a["market"] = a["market"].replace(MAROBS)
    mk = (a.groupby(["market", "lat", "lon"])["com_price"]
            .agg(p0="first", p1="last").reset_index())
    mk["change"] = (mk["p1"] / mk["p0"] - 1) * 100

    ob = mk.groupby("market", as_index=False)["change"].mean()
    ob["distortion"] = ob["change"] - ob["change"].mean()

    fig = px.choropleth_map(ob, geojson=GEO, locations="market",
                        featureidkey="properties.name",
                        color="distortion",
                        color_continuous_scale="RdBu_r",
                        color_continuous_midpoint=0,
                        map_style="carto-darkmatter",
                        center={"lat": 49, "lon": 32}, zoom=4.5)

    title, sub = "Regional Oblast Distortion", f"Mean price change per oblast, {t0} → {t1}."

    return fig, title, sub, None