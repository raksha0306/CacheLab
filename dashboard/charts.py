import plotly.express as px

COLORS = {"Hit": "#43D9BB", "Miss": "#FF956B"}


def rates(result):
    chart = px.pie(names=list(COLORS), values=[result["hits"], result["misses"]],
                   color=list(COLORS), color_discrete_map=COLORS, hole=.74)
    chart.update_traces(sort=False, textinfo="none")
    chart.add_annotation(text=f"{result['hit_rate']:.1%}<br>hit rate", showarrow=False,
                         font_size=20)
    return chart.update_layout(height=270, margin=dict(t=15, b=15, l=5, r=5))


def timeline(events):
    chart = px.scatter(events, x="Step", y="Set", color="Result",
                       color_discrete_map=COLORS, symbol="Result",
                       hover_data=["Address", "Way", "Tag", "Evicted tag"])
    chart.update_traces(marker_size=9)
    return chart.update_layout(height=300, margin=dict(t=20, b=10))


def cumulative(events):
    ratio = events["Result"].eq("Hit").cumsum() / events["Step"]
    chart = px.line(x=events["Step"], y=ratio, labels={"x":"Access", "y":"Hit rate"},
                    color_discrete_sequence=[COLORS["Hit"]], markers=len(events) < 30)
    chart.update_yaxes(range=[0, 1.02], tickformat=".0%")
    return chart.update_layout(height=270, margin=dict(t=15, b=10))


def comparison(frame):
    chart = px.bar(frame, x=frame.index, y=["Hit", "Miss"], color_discrete_map=COLORS,
                   labels={"value":"Rate", "variable":"Outcome", "index":""},
                   text_auto=".1%")
    chart.update_yaxes(tickformat=".0%", range=[0, 1])
    return chart.update_layout(height=300, margin=dict(t=15, b=10))
