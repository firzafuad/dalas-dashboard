from dash import html, dcc

def btn_style(active):
    return {"background": "#2563eb" if active else "#0b1220", "color": "#e6edf7",
            "border": f"1px solid {"#2563eb" if active else "#1c2740"}", "borderRadius": "8px",
            "padding": "9px 16px", "fontSize": "13px", "fontWeight": 600, "cursor": "pointer",
            "marginRight": "8px", "marginBottom": "8px"}


def kpi(id_, label, sub):
    return html.Div(className="card", style={"flex": 1}, children=[
        html.Div(label, className="label"),
        html.Div(id=f"{id_}-val", style={"fontSize": "26px", "fontWeight": 700}),
        html.Div(sub, id=f"{id_}-sub", style={"fontSize": "11px", "color": "#7d8aa5", "marginTop": "4px"}),
    ])


def dd(id_, label):
    return html.Div(style={"flex": 1}, children=[html.Div(label, className="label"), dcc.Dropdown(id=id_, clearable=False, style={"fontSize": "13px"})])

def render_text(text) :
    paragraphs = [p for p in text.split("\n") if p.strip()]
    return [html.P(p, style={"marginBottom": "1em"}) for p in paragraphs]

def layout_base(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0b1220", plot_bgcolor="#0b1220",
                      margin=dict(l=50, r=50, t=20, b=40), hovermode="x unified",
                      legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"),
                      font=dict(color="#e6edf7"))
    fig.update_xaxes(gridcolor="#1c2740")
    fig.update_yaxes(gridcolor="#1c2740")
    return fig