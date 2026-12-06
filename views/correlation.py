import plotly.graph_objects as go

def build(fig, d) :
    food = d.food
    fx = d.fx
    p = food.pivot_table(index="date", columns="category", values="com_price", aggfunc="mean")
    p["USD/UAH"] = fx.groupby("date")["fx_price"].mean()
    corr = p.corr().round(2)
    fig.add_trace(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1,
                             colorscale="RdBu", reversescale=True, text=corr.values, texttemplate="%{text}",
                             hovertemplate="<b>%{y} x %{x}</b><br>%{z}<extra></extra>"))
    fig.update_layout(hovermode="closest")
    title, sub = "Correlation Heatmap Matrix", "Monthly mean price by category vs. exchange rate."

    return fig, title, sub