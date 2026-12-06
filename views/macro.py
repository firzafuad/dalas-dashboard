import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data import *
from theme import C

def build(fig, d) :
    fx = d.fx
    pfts = d.pfts

    food = d.food
    food = food.groupby("date").agg(com_price=("com_price", "mean"), com_usdprice=("com_usdprice", "mean")).reset_index()
    p0, f0 = food["com_price"].iloc[0], food["com_usdprice"].iloc[0]
    food["idx_uah"] = food["com_price"] / p0 * 100
    food["idx_usd"] = food["com_usdprice"] / f0 * 100

    t0, t1 = fx["date"].min(), fx["date"].max()
    
    fig = make_subplots(
        rows=2, cols=1,
        row_heights=[0.6, 0.4],
        shared_xaxes=True,
        vertical_spacing=0.1,
        specs=[[{"secondary_y": True}], [{"type": "scatter"}]]
    )
    fig.add_trace(go.Scatter(x=food["date"], y=food["idx_uah"], name="Food Price Index (UAH)", mode="lines",
                             line=dict(color=C["red"]), fill="tozeroy", fillcolor="rgba(255,107,107,.12)",
                             hovertemplate="%{y:.1f}"), secondary_y=False, row=1, col=1)
    fig.add_trace(go.Scatter(x=fx["date"], y=fx["fx_price"], name="USD/UAH Exchange Rate", mode="lines",
                             line=dict(color=C["yellow"]), hovertemplate="%{y:.2f}"), secondary_y=False, row=1, col=1)
    fig.add_trace(go.Scatter(x=food["date"], y=food["idx_usd"], name="Food Price (USD equiv)", mode="lines",
                             line=dict(color=C["blue"], dash="dash"), yaxis="y2", hovertemplate="%{y:.1f}"), secondary_y=True, row=1, col=1)
    
    fig.add_trace(go.Scatter(x=pfts["date"], y=pfts["pfts_index"], name="PFTS Index", mode="lines",
                             line=dict(color=C["green"]), hovertemplate="%{y:.1f}"), row=2, col=1)

    fig.update_yaxes(title_text="Food Index & FX Rate", secondary_y=False, row=1, col=1)
    fig.update_yaxes(title_text="Food Price Index (USD equiv)", secondary_y=True, row=1, col=1)
    fig.update_yaxes(title_text="PFTS Index", row=2, col=1)

    fig.update_xaxes(unifiedhovertitle=dict(text="<b>%{x|%A, %B %d, %Y}</b>"))
    fig.update_xaxes(title_text="Date", row=2, col=1)

    fig.update_layout(hovermode='x unified')

    title = f"Macro Co-Movement: Food Price Index (UAH vs USD) & Exchange Rate ({t0} - {t1})"
    sub = "Click any war milestone card below to inspect its economic impact snapshot."

    return fig, title, sub