C = dict(bg="#050914", card="#0b1220", border="#1c2740", text="#e6edf7", mute="#7d8aa5",
         red="#ff6b6b", yellow="#fbbf24", blue="#60a5fa", green="#10b981", accent="#2563eb")
CARD = {"background": C["card"], "border": f"1px solid {C['border']}", "borderRadius": "10px",
        "padding": "14px 16px"}
LABEL = {"fontSize": "11px", "color": C["mute"], "fontWeight": 600, "letterSpacing": ".04em",
         "textTransform": "uppercase", "marginBottom": "6px"}

def layout_base(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor=C["card"], plot_bgcolor=C["card"],
                      margin=dict(l=50, r=50, t=20, b=40), hovermode="x unified",
                      legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"),
                      font=dict(color=C["text"]))
    fig.update_xaxes(gridcolor=C["border"])
    fig.update_yaxes(gridcolor=C["border"])
    return fig