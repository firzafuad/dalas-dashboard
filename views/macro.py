import plotly.graph_objects as go
from dash import html

from data import *
from theme import C, CARD

def build(fig, d) :
    fx = d.fx
    events = d.events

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
    ms = [m for m in MILESTONES if fx["month"].min() <= m[0] <= fx["month"].max()]
    ymax = max(food["idx_uah"].max(), fx["fx_price"].max())
    for m in ms:
        fig.add_shape(type="line", x0=m[0], x1=m[0], y0=0, y1=1, xref="x", yref="paper",
                      line=dict(color=C["mute"], width=1, dash="dot"))
    if ms:
        fig.add_trace(go.Scatter(x=events["date"], y=[ymax * 1.05] * len(events), mode="markers",
                                 marker=dict(symbol="star", size=11, color=C["red"]), name="War milestones",
                                 text=events["event"], hovertemplate="%{text}<extra></extra>"))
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
    for i, (date, name, cat, desc, fx, pfts) in enumerate(ms):
        cards.append(html.Div(id={"type": "ms", "i": MILESTONES.index((date, name, cat, desc, fx, pfts))}, n_clicks=0,
                              style={**{k: v for k, v in CARD.items() if k != "background"}, "background":"#050914", "cursor": "pointer", "padding": "8px 10px"},
                              children=[html.Div(style={"display":"flex","marginBottom":"0.25rem","justifyContent":"space-between","alignItems":"center"},
                                                 children=[html.Div(date.strftime("%Y-%m"), style={"fontSize": "12px", "color": C["blue"]}),
                                                           html.Span(cat, style={"fontSize": "12px", "fontWeight":"600", "padding":"4px 8px", "borderRadius":"4px", "background-color":"#0b1220"})]),
                                        html.Div(name, style={"fontSize": "16px", "fontWeight": 600}),
                                        html.Div(desc, style={"fontSize": "12px"})]
                              ))

    cardsDiv = html.Div(className="card-container", children=cards)
    title = f"Macro Co-Movement: Food Price Index (UAH vs USD) & Exchange Rate ({t0} - {t1})"
    sub = "Click any war milestone card below to inspect its economic impact snapshot."

    return fig, title, sub, cardsDiv