import plotly.express as px

def create_bar_chart(data, x, y, title):
    fig = px.bar(data, x=x, y=y, title=title)
    return fig
