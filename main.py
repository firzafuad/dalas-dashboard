import pandas as pd
from dash import Dash, dcc, html
import callbacks

from data import DATES, ts
from components import *

external_stylesheets = ['./assets/dark.css']

app = Dash(__name__, external_stylesheets=external_stylesheets)
app.layout = html.Div(
    children=[
        dcc.Store(id="view", data="A"),
        # filters
        html.Div(className="card", style={"marginBottom": "16px"}, children=[
            html.Div(style={"display": "flex", "justifyContent": "space-between", "marginBottom": "12px"}, children=[
                html.Div("Global Dataset Filters (Synchronized Across All Views)", style={"fontWeight": 600}),
                html.Div(id="badge", style={"fontSize": "11px", "color": "#60a5fa", "border": f"1px solid {"#2563eb"}",
                                            "borderRadius": "12px", "padding": "3px 10px"}),
            ]),
            html.Div(style={"display": "flex", "gap": "16px", "alignItems": "flex-start"}, children=[
                html.Div(style={"flex": 1.4}, children=[
                    html.Div("Timeline range", className="label"),
                    dcc.RangeSlider(id="range", min=ts[0], max=ts[-1], value=[ts[0], ts[-1]],
                                    step=None, marks={i: d.strftime("%d %b") for i, d in zip(ts, DATES)},
                                    tooltip={"transform": "dateFormat"}, allowCross=False, allow_direct_input=False),
                ]),
                dd("oblast", "Specific oblast"),
                dd("category", "Commodity category"),
                dd("item", "Commodity item"),
            ]),
        ]),
        # KPIs
        html.Div(style={"display": "flex", "gap": "14px", "marginBottom": "16px"}, children=[
            kpi("k1", "Filtered sample size", "rows"),
            kpi("k2", "USD / UAH rate shift", "exchange rate change"),
            kpi("k3", "Food basket inflation (UAH)", "Relative to window start baseline"),
            kpi("k4", "Real USD price pass-through", "Currency-adjusted price stability"),
        ]),
        # view buttons
        html.Div([
            html.Button("View A: Macro Time-Series & War Milestones", className="view-button", id="b-A", n_clicks=0),
            html.Button("View B: Regional Oblast Distortion", className="view-button", id="b-B", n_clicks=0),
            html.Button("View C: Commodity Distribution", className="view-button", id="b-C", n_clicks=0),
            html.Button("View D: Correlation Heatmap", className="view-button", id="b-D", n_clicks=0),
        ], style={"borderBottom": f"1px solid {"#1c2740"}", "marginBottom": "16px"}),
        # main chart
        html.Div(children=[
            html.Div(className="card", style={"marginBottom": "16px"}, children=[
                html.Div(id="title", style={"fontWeight": 700, "fontSize": "16px"}),
                html.Div(id="subtitle", style={"fontSize": "12px", "color": "#7d8aa5", "marginBottom": "6px"}),
                dcc.Graph(id="graph", style={"height": "720px"}, config={"displaylogo": False}),
            ]),
            html.Div(id="detail", style={"marginTop": "12px", "fontSize": "13px"}),
        ]),
    ],
)

if __name__ == "__main__":
    app.run(debug=True)