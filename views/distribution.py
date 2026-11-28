import plotly.graph_objects as go

def build(fig, d) :
    food = d.food
    for cat_name, sub_d in food.groupby("category"):
        fig.add_trace(go.Box(y=sub_d["com_price"], name=cat_name, boxmean=True))
    fig.update_layout(hovermode="closest", yaxis_title="Price (UAH)", yaxis_type="log", showlegend=False)
    title, sub = "Commodity Distribution & Dispersion", "Price spread per commodity category (log scale)."

    return fig, title, sub, []