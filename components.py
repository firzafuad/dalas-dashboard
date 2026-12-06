from theme import *
from dash import html, dcc

def btn_style(active):
    return {"background": C["accent"] if active else C["card"], "color": C["text"],
            "border": f"1px solid {C['accent'] if active else C['border']}", "borderRadius": "8px",
            "padding": "9px 16px", "fontSize": "13px", "fontWeight": 600, "cursor": "pointer",
            "marginRight": "8px", "marginBottom": "8px"}


def kpi(id_, label, sub):
    return html.Div(style={**CARD, "flex": 1}, children=[
        html.Div(label, style=LABEL),
        html.Div(id=f"{id_}-val", style={"fontSize": "26px", "fontWeight": 700}),
        html.Div(sub, id=f"{id_}-sub", style={"fontSize": "11px", "color": C["mute"], "marginTop": "4px"}),
    ])


def dd(id_, label):
    return html.Div(style={"flex": 1}, children=[html.Div(label, style=LABEL), dcc.Dropdown(id=id_, clearable=False, style={"fontSize": "13px"})])

def render_text(text) :
    paragraphs = [p for p in text.split("\n") if p.strip()]
    return [html.P(p, style={"marginBottom": "1em"}) for p in paragraphs]