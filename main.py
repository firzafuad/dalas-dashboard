import pandas as pd
from dash import Dash, dcc, html
import callbacks

from data import MONTHS
from theme import *
from components import *

external_stylesheets = ['./assets/dark.css']

app = Dash(__name__, external_stylesheets=external_stylesheets)
app.layout = html.Div(
    style={"background": C["bg"], "color": C["text"], "minHeight": "100vh", "padding": "20px",
           "fontFamily": "Inter, system-ui, sans-serif"},
    children=[
        dcc.Store(id="view", data="A"),
        # filters
        html.Div(style={**CARD, "background":"#050914", "marginBottom": "16px"}, children=[
            html.Div(style={"display": "flex", "justifyContent": "space-between", "marginBottom": "12px"}, children=[
                html.Div("Global Dataset Filters (Synchronized Across All Views)", style={"fontWeight": 600}),
                html.Div(id="badge", style={"fontSize": "11px", "color": C["blue"], "border": f"1px solid {C['accent']}",
                                            "borderRadius": "12px", "padding": "3px 10px"}),
            ]),
            html.Div(style={"display": "flex", "gap": "16px", "alignItems": "flex-start"}, children=[
                html.Div(style={"flex": 1.4}, children=[
                    html.Div("Timeline range", style=LABEL),
                    dcc.RangeSlider(id="range", min=0, max=len(MONTHS) - 1, step=1, value=[0, len(MONTHS) - 1],
                                    allowCross=False, tooltip={"transform": "monthFormat"},
                                    marks={i: pd.Timestamp(m).strftime("%Y-%m") for i, m in enumerate(MONTHS) if i % 12 == 0},
                                    allow_direct_input=False),
                ]),
                dd("oblast", "Specific oblast"),
                dd("category", "Commodity category"),
                dd("item", "Commodity item"),
                html.Div(style={"flex":1}, id="datescatter")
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
            html.Button("View A: Macro Time-Series & War Milestones", id="b-A", n_clicks=0),
            html.Button("View B: Regional Oblast Distortion", id="b-B", n_clicks=0),
            html.Button("View C: Commodity Distribution", id="b-C", n_clicks=0),
            html.Button("View D: Correlation Heatmap", id="b-D", n_clicks=0),
        ], style={"borderBottom": f"1px solid {C['border']}", "marginBottom": "16px"}),
        # main chart
        html.Div(children=[
            html.Div(style={**CARD, "marginBottom": "16px"}, children=[
                html.Div(id="title", style={"fontWeight": 700, "fontSize": "16px"}),
                html.Div(id="subtitle", style={"fontSize": "12px", "color": C["mute"], "marginBottom": "6px"}),
                dcc.Graph(id="graph", style={"height": "480px"}, config={"displaylogo": False}),
            ]),
            html.Div(id="detail", style={"marginTop": "12px", "fontSize": "13px"}),
            html.Div(id="cards", style={**CARD, "display": "flex", "gap": "10px", "flexWrap": "wrap", "marginTop": "10px"}),
        ]),
    ],
)

if __name__ == "__main__":
    app.run(debug=True)