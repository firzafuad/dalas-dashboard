from dash import callback, Input, Output, State, html, ALL, ctx
import plotly.graph_objects as go
import pandas as pd

from data import monthly, get_subset, df, MILESTONES, events
from components import *
from views import macro, regional, distribution, correlation

VIEWS = {"A": macro.build, "B": regional.build,
         "C": distribution.build, "D": correlation.build}

@callback(Output("oblast", "options"), Output("oblast", "value"), Input("oblast", "id"))
def oblast_opts(_):
    return ["All"] + sorted(df["oblast"].dropna().unique()), "All"


@callback(Output("category", "options"), Output("category", "value"), Input("category", "id"))
def cat_opts(_):
    return ["All"] + sorted(df["category"].dropna().unique()), "All"

@callback(Output("item", "options"), Output("item", "value"), Input("category", "value"))
def item_opts(cat):
    if cat == "All" :
        return ["All"] + sorted(df["item"].dropna().unique()), "All"
    return ["All"] + sorted(df[df["category"] == cat]["item"].dropna().unique()), "All"


@callback(Output("view", "data"), [Input(f"b-{v}", "n_clicks") for v in "ABCD"], prevent_initial_call=True)
def set_view(*_):
    return ctx.triggered_id[-1]

@callback([Output(f"b-{v}", "style") for v in "ABCD"], Input("view", "data"))
def style_btns(v):
    return [btn_style(v == x) for x in "ABCD"]

@callback(Output("datescatter", "children"), Input("graph", "clickData"), prevent_initial_call=True)
def showdate(x):
    date = x["points"][0]["x"]
    return html.Div(events[pd.to_datetime(date)])


@callback(
    Output("badge", "children"), Output("k1-val", "children"), Output("k1-sub", "children"),
    Output("k2-val", "children"), Output("k2-sub", "children"),
    Output("k3-val", "children"), Output("k3-val", "style"),
    Output("k4-val", "children"), Output("k4-val", "style"),
    Input("range", "value"), Input("oblast", "value"), Input("category", "value"), Input("item", "value"),
)
def kpis(rng, oblast, cat, item):
    s = get_subset(rng, oblast, cat, item)
    if s.fx.empty:
        return "No data", "0", "rows", "-", "", "-", {}, "-", {}
    g = monthly(s.food)
    t0, t1 = g["month"].iloc[0].strftime("%Y-%m"), g["month"].iloc[-1].strftime("%Y-%m")
    infl = g["idx_uah"].iloc[-1] / 100 - 1
    real = g["idx_usd"].iloc[-1] / 100 - 1
    fx_agg = s.fx.groupby("month").agg(fx_price=("fx_price", "mean")).reset_index()
    fx0, fx1 = fx_agg["fx_price"].iloc[0], fx_agg["fx_price"].iloc[-1]
    return (
        f"Active Subset: {len(s.food):,} rows • {s.food['oblast'].nunique()} oblasts • {g.shape[0]} months",
        f"{len(s.food):,}", f"{s.food['oblast'].nunique()} oblasts • {t0} → {t1}",
        f"{fx0:.1f} → {fx1:.1f}", f"{fx1 / fx0 - 1:+.1%} exchange rate change",
        f"{infl:+.1%}", {"fontSize": "26px", "fontWeight": 700, "color": C["red"]},
        f"{real:+.1%}", {"fontSize": "26px", "fontWeight": 700, "color": C["blue"]},
    )


@callback(
    Output("graph", "figure"), Output("title", "children"), Output("subtitle", "children"), Output("cards", "children"),
    Input("view", "data"), Input("range", "value"), Input("oblast", "value"), Input("category", "value"), Input("item", "value"),
)
def render(view, rng, oblast, cat, item):
    d = get_subset(rng, oblast, cat, item)
    fig = go.Figure()
    if d.food.empty:
        return layout_base(fig), "No data", "Adjust the filters.", []

    fig, title, sub, cards = VIEWS[view](fig, d)
    return layout_base(fig), title, sub, cards


@callback(Output("detail", "children"), Input({"type": "ms", "i": ALL}, "n_clicks"),
              State("range", "value"), State("oblast", "value"), State("category", "value"),
              prevent_initial_call=True)
def milestone_detail(_, rng, oblast, cat):
    if not ctx.triggered_id:
        return ""
    date, name, categ, desc, fx, pfts = MILESTONES[ctx.triggered_id["i"]]
    
    s = get_subset(rng, oblast, cat, "All")

    fx_agg = s.fx.groupby("month").agg(fx_price=("fx_price", "mean")).reset_index()
    fx_agg = fx_agg.set_index("month")
    food_agg = monthly(s.food).set_index("month")
    if date not in fx_agg.index:
        return ""
    i = food_agg.index.get_loc(date)
    row = food_agg.iloc[i]
    prev = food_agg.iloc[i - 1] if i > 0 else row

    row_fx = fx_agg.iloc[i]
    prev_fx = fx_agg.iloc[i-1] if i > 0 else row_fx

    return html.Div(style={**CARD, "borderLeft": f"3px solid {C['red']}"}, children=[
        html.Div(f"{name} ({date:%Y-%m})", style={"fontWeight": 700}),
        html.Div(desc, style={"color": C["mute"], "margin": "4px 0 8px"}),
        html.Div(f"Food index (UAH): {row.idx_uah:.1f} ({row.idx_uah / prev.idx_uah - 1:+.1%} m/m)  |  "
                 f"USD/UAH: {row_fx.fx_price:.2f} ({row_fx.fx_price / prev_fx.fx_price - 1:+.1%} m/m)  |  "
                 f"Food price (USD equiv): {row.idx_usd:.1f} ({row.idx_usd / prev.idx_usd - 1:+.1%} m/m)"),
    ])
