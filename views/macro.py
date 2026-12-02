import plotly.graph_objects as go
from dash import html

from data import *
from theme import C

def build(fig, d) :
    fx = d.fx

    food = d.food
    food = food.groupby("month").agg(com_price=("com_price", "mean"), com_usdprice=("com_usdprice", "mean")).reset_index()
    p0, f0 = food["com_price"].iloc[0], food["com_usdprice"].iloc[0]
    food["idx_uah"] = food["com_price"] / p0 * 100
    food["idx_usd"] = food["com_usdprice"] / f0 * 100

    pfts = d.pfts

    t0, t1 = fx["month"].min(), fx["month"].max()
    
    cards = []
    fig.add_trace(go.Scatter(x=food["month"], y=food["idx_uah"], name="Food Price Index (UAH)", mode="lines",
                             line=dict(color=C["red"], width=2), fill="tozeroy", fillcolor="rgba(255,107,107,.12)",
                             hovertemplate="%{y:.1f}"))
    fig.add_trace(go.Scatter(x=fx["date"], y=fx["fx_price"], name="USD/UAH Exchange Rate", mode="lines",
                             line=dict(color=C["yellow"], width=2), hovertemplate="%{y:.2f}"))
    fig.add_trace(go.Scatter(x=food["month"], y=food["idx_usd"], name="Food Price (USD equiv)", mode="lines",
                             line=dict(color=C["blue"], width=1.5, dash="dash"), yaxis="y2", hovertemplate="%{y:.1f}"))

    fig.update_layout(
        hovermode='x unified',
        xaxis=dict(
            title_text='Date',
            unifiedhovertitle=dict(
                text='<b>%{x|%A, %B %d, %Y}</b>'
            )
        ),
        yaxis=dict(title="Food Index & FX Rate", rangemode="tozero"),
        yaxis2=dict(title="Food Price (USD equiv)", overlaying="y", side="right", showgrid=False))

    title = f"Macro Co-Movement: Food Price Index (UAH vs USD) & Exchange Rate ({t0} - {t1})"
    sub = "Click any war milestone card below to inspect its economic impact snapshot."

    return fig, title, sub