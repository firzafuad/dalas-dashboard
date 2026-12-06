from dash import callback, Input, Output, html, ctx
from dash.exceptions import PreventUpdate
import plotly.graph_objects as go
import pandas as pd

from data import aggregate, get_subset, df
from components import *
from views import macro, regional, distribution, correlation

VIEWS = {"A": macro.build, "B": regional.build,
         "C": distribution.build, "D": correlation.build}

@callback(Output("oblast", "options"), Output("oblast", "value"), Input("oblast", "id"))
def oblast_opts(_):
    oblasts = sorted(df["oblast"].dropna().unique())
    return oblasts, oblasts


@callback(Output("category", "options"), Output("category", "value"), Input("category", "id"))
def cat_opts(_):
    cats = sorted(df["category"].dropna().unique())
    return cats, cats

@callback(Output("item", "options"), Output("item", "value"), Input("category", "value"))
def item_opts(cat):
    cats = sorted(df["category"].dropna().unique())
    if len(cat) == len(cats) :
        items = sorted(df["item"].dropna().unique())
    else :
        items = sorted(df[df["category"].isin(cat)]["item"].dropna().unique())
    return items, items


@callback(Output("view", "data"), [Input(f"b-{v}", "n_clicks") for v in "ABCD"], prevent_initial_call=True)
def set_view(*_):
    return ctx.triggered_id[-1]

@callback([Output(f"b-{v}", "style") for v in "ABCD"], Input("view", "data"))
def style_btns(v):
    return [btn_style(v == x) for x in "ABCD"]

@callback(
    Output("badge", "children"), Output("k1-val", "children"), Output("k1-sub", "children"),
    Output("k2-val", "children"), Output("k2-sub", "children"),
    Output("k3-val", "children"), Output("k3-val", "style"),
    Output("k4-val", "children"), Output("k4-val", "style"),
    Input("range", "value"), Input("oblast", "value"), Input("category", "value"), Input("item", "value"),
)
def kpis(rng, oblast, cat, item):
    s = get_subset(rng, oblast, cat, item)
    if s.food.empty:
        return "No data", "0", "rows", "-", "", "-", {}, "-", {}
    g = aggregate(s.food)
    t0, t1 = g["date"].iloc[0].strftime("%Y-%m"), g["date"].iloc[-1].strftime("%Y-%m")
    infl = g["idx_uah"].iloc[-1] / 100 - 1
    real = g["idx_usd"].iloc[-1] / 100 - 1

    fx_agg = s.fx.groupby("month").agg(fx_price=("fx_price", "mean")).reset_index()
    fx0, fx1 = fx_agg["fx_price"].iloc[0], fx_agg["fx_price"].iloc[-1]
    return (
        f"Active Subset: {len(s.food):,} rows • {s.food['oblast'].nunique()} oblasts • {g.shape[0]} months",
        f"{len(s.food):,}", f"{s.food['oblast'].nunique()} oblasts • {t0} → {t1}",
        f"{fx0:.1f} → {fx1:.1f}", f"{fx1 / fx0 - 1:+.1%} exchange rate change",
        f"{infl:+.1%}", {"fontSize": "26px", "fontWeight": 700, "color": "#ff6b6b"},
        f"{real:+.1%}", {"fontSize": "26px", "fontWeight": 700, "color": "#60a5fa"},
    )


@callback(
    Output("graph", "figure"), Output("title", "children"), Output("subtitle", "children"),
    Input("view", "data"), Input("range", "value"), Input("oblast", "value"), Input("category", "value"), Input("item", "value"),
)
def render(view, rng, oblast, cat, item):
    d = get_subset(rng, oblast, cat, item)
    fig = go.Figure()
    if d.food.empty:
        return layout_base(fig), "No data", "Adjust the filters."

    fig, title, sub = VIEWS[view](fig, d)
    return layout_base(fig), title, sub


@callback(Output("detail", "children"), Input("graph", "clickData"), Input("view", "data"),
              prevent_initial_call=True)
def milestone_detail(clickData, view):
    if ctx.triggered_id != "graph" :
        return None
    if view != "A" :
        raise PreventUpdate
    
    s = get_subset()
    date = pd.to_datetime(clickData["points"][0]["x"], errors='coerce')

    if pd.isna(date) :
        raise PreventUpdate

    event = s.events[s.events["date"] == date]
    if event.empty :
        event = pd.DataFrame({"date": [date], "month":[date.replace(day=1)], "event": ["No event recorded"]})

    food = aggregate(s.food, "month").set_index("month")

    j = food.index.get_loc(date.to_period("M").to_timestamp())
    food_row = food.iloc[j]
    food_prev = food.iloc[j - 1] if j > 0 else food_row

    fx = s.fx
    i = fx["date"].searchsorted(date)
    fx_row = fx.iloc[i]
    fx_prev = fx.iloc[i - 1] if i > 0 else fx_row

    pfts = s.pfts
    pfts_row = pfts.iloc[i]

    return html.Div(className="card", style={"borderLeft": "3px solid #ff6b6b"}, children=[
        html.Div(f"{date:%Y-%m-%d}", style={"fontWeight": 700, "font-size": "14px"}),
        html.Div(style={'display':"flex"}, children=[
            html.Div(style={"color": "#7d8aa5", "margin": "4px 0 8px", "flex": "2"}, children=render_text(event.event.values[0])),
            html.Div(className="idx-card", children=[
                html.Div("Economic Snapshot", style={"font-size": "14px", "font-weight": "bolder", "border-bottom": "1px solid #1c2740"}, className="idx-container"),
                html.Div(className="idx-container", children=[
                    html.Span("Food index (UAH):", className="idx-param"),
                    html.Span(f"{food_row.idx_uah:.1f} ({food_row.idx_uah / food_prev.idx_uah - 1:+.1%})", className="idx-val"),
                ]),
                html.Div(className="idx-container", children=[
                    html.Span("USD/UAH:", className="idx-param"),
                    html.Span(f"{fx_row.fx_price:.2f} ({fx_row.fx_price / fx_prev.fx_price - 1:+.1%})", className="idx-val"),
                ]),
                html.Div(className="idx-container", children=[
                    html.Span("PFTS index", className="idx-param"),
                    html.Span(f"{pfts_row.pfts_index:.2f} ({pfts_row.variation:+.1%})", className="idx-val")
                ]),
            ]),
        ]),
    ])
