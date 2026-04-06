import dash
from dash import html, dcc, Input, Output, dash_table
import requests

app = dash.Dash(__name__)


def fetch_chart(endpoint):
    res = requests.get(f"http://127.0.0.1:8000/api/charts/{endpoint}")
    return res.json()


def fetch_insights():
    res = requests.get("http://127.0.0.1:8000/api/insights")
    return res.json()["insights"]


def fetch_kpis():
    try:
        res = requests.get("http://127.0.0.1:8000/api/kpis", timeout=10)
        return res.json()
    except:
        return {"total": 0, "movies": 0, "shows": 0,
                "countries": 0, "avg_duration": 0}


def fetch_table():
    try:
        res = requests.get("http://127.0.0.1:8000/api/table", timeout=10)
        return res.json()
    except:
        return []


# card style reused for all 5 KPI boxes
card = {
    "backgroundColor": "#1a1a1a",
    "padding": "20px 24px",
    "borderRadius": "10px",
    "flex": "1",
    "textAlign": "center",
    "border": "1px solid #333"
}

app.layout = html.Div([

    # Header
    html.H1("Netflix Data Insights Dashboard",
            style={"textAlign": "center", "color": "#E50914",
                   "padding": "20px", "fontSize": "32px"}),

    html.Hr(style={"borderColor": "#333"}),

    # ── KPI CARDS ──────────────────────────────────────
    html.Div([
        html.Div([
            html.H2(id="kpi-total",
                    style={"color": "#E50914", "margin": "0",
                           "fontSize": "36px"}),
            html.P("Total Titles",
                   style={"color": "#aaa", "margin": "4px 0 0",
                          "fontSize": "13px"})
        ], style=card),

        html.Div([
            html.H2(id="kpi-movies",
                    style={"color": "#E50914", "margin": "0",
                           "fontSize": "36px"}),
            html.P("Movies",
                   style={"color": "#aaa", "margin": "4px 0 0",
                          "fontSize": "13px"})
        ], style=card),

        html.Div([
            html.H2(id="kpi-shows",
                    style={"color": "#E50914", "margin": "0",
                           "fontSize": "36px"}),
            html.P("TV Shows",
                   style={"color": "#aaa", "margin": "4px 0 0",
                          "fontSize": "13px"})
        ], style=card),

        html.Div([
            html.H2(id="kpi-countries",
                    style={"color": "#E50914", "margin": "0",
                           "fontSize": "36px"}),
            html.P("Countries",
                   style={"color": "#aaa", "margin": "4px 0 0",
                          "fontSize": "13px"})
        ], style=card),

        html.Div([
            html.H2(id="kpi-duration",
                    style={"color": "#E50914", "margin": "0",
                           "fontSize": "36px"}),
            html.P("Avg Movie Duration (mins)",
                   style={"color": "#aaa", "margin": "4px 0 0",
                          "fontSize": "13px"})
        ], style=card),

    ], style={"display": "flex", "gap": "16px",
              "padding": "20px"}),

    # ── KEY INSIGHTS ───────────────────────────────────
    html.Div([
        html.H3("Key Insights",
                style={"color": "#E50914", "marginBottom": "12px"}),
        html.Ul([
            html.Li(i, style={"color": "white",
                              "marginBottom": "8px",
                              "fontSize": "14px"})
            for i in fetch_insights()
        ], style={"columns": "2", "columnGap": "40px"})
    ], style={"padding": "20px 40px",
              "backgroundColor": "#1a1a1a",
              "margin": "20px",
              "borderRadius": "10px",
              "border": "1px solid #333"}),

    # ── ROW 1 CHARTS ───────────────────────────────────
    html.Div([
        html.Div([dcc.Graph(figure=fetch_chart("content-type"))],
                 style={"width": "48%", "display": "inline-block"}),
        html.Div([dcc.Graph(figure=fetch_chart("ratings"))],
                 style={"width": "48%", "display": "inline-block",
                        "float": "right"}),
    ], style={"padding": "20px"}),

    # ── ROW 2 CHARTS ───────────────────────────────────
    html.Div([
        html.Div([dcc.Graph(figure=fetch_chart("countries"))],
                 style={"width": "48%", "display": "inline-block"}),
        html.Div([dcc.Graph(figure=fetch_chart("release-trend"))],
                 style={"width": "48%", "display": "inline-block",
                        "float": "right"}),
    ], style={"padding": "20px"}),

    # ── INTERACTIVE HISTOGRAM ──────────────────────────
    html.Div([
        html.H3("Release Year Distribution (Interactive)",
                style={"textAlign": "center", "color": "#E50914",
                       "marginBottom": "12px"}),
        dcc.Dropdown(
            id="type-filter",
            options=[
                {"label": "All", "value": "all"},
                {"label": "Movies", "value": "Movie"},
                {"label": "TV Shows", "value": "TV Show"}
            ],
            value="all",
            clearable=False,
            style={"width": "80%", "margin": "auto", "color": "black"}
        ),
        dcc.Graph(id="histogram-chart")
    ], style={"padding": "20px",
              "backgroundColor": "#1a1a1a",
              "margin": "20px",
              "borderRadius": "10px",
              "border": "1px solid #333"}),

    # ── WORLD MAP ──────────────────────────────────────────
    html.Div([
        html.H3("Netflix Content by Country (World Map)",
                style={"color": "#E50914", "marginBottom": "12px",
                       "textAlign": "center"}),
        dcc.Graph(figure=fetch_chart("worldmap"))
    ], style={"padding": "20px",
              "backgroundColor": "#1a1a1a",
              "margin": "20px",
              "borderRadius": "10px",
              "border": "1px solid #333"}),

    # ── DATA TABLE ─────────────────────────────────────
    html.Div([
        html.H3("Netflix Dataset Explorer",
                style={"color": "#E50914", "marginBottom": "8px"}),
        html.P("Search, filter and sort 200 Netflix titles below",
               style={"color": "#aaa", "fontSize": "13px",
                      "marginBottom": "16px"}),
        dash_table.DataTable(
            id='data-table',
            columns=[
                {"name": "Title",   "id": "title"},
                {"name": "Type",    "id": "type"},
                {"name": "Country", "id": "country"},
                {"name": "Year",    "id": "release_year"},
                {"name": "Rating",  "id": "rating"},
                {"name": "Genre",   "id": "listed_in"},
            ],
            data=fetch_table(),
            page_size=10,
            filter_action="native",
            sort_action="native",
            sort_mode="multi",
            style_table={"overflowX": "auto"},
            style_cell={
                "backgroundColor": "#222222",
                "color": "white",
                "border": "1px solid #444",
                "textAlign": "left",
                "padding": "10px",
                "fontSize": "13px",
                "maxWidth": "200px",
                "overflow": "hidden",
                "textOverflow": "ellipsis"
            },
            style_header={
                "backgroundColor": "#E50914",
                "color": "white",
                "fontWeight": "bold",
                "fontSize": "13px",
                "border": "1px solid #E50914"
            },
            style_filter={
                "backgroundColor": "#333333",
                "color": "white"
            },
            style_data_conditional=[{
                "if": {"row_index": "odd"},
                "backgroundColor": "#1a1a1a"
            }]
        )
    ], style={"padding": "20px 40px",
              "backgroundColor": "#1a1a1a",
              "margin": "20px",
              "borderRadius": "10px",
              "border": "1px solid #333"}),

], style={
    "fontFamily": "Arial",
    "backgroundColor": "#111111",
    "color": "white",
    "minHeight": "100vh"
})


# ── CALLBACKS ──────────────────────────────────────────
@app.callback(
    Output("histogram-chart", "figure"),
    Input("type-filter", "value")
)
def update_histogram(selected_type):
    url = f"http://127.0.0.1:8000/api/charts/release-year-histogram?type={selected_type}"
    res = requests.get(url)
    return res.json()


@app.callback(
    Output("kpi-total",     "children"),
    Output("kpi-movies",    "children"),
    Output("kpi-shows",     "children"),
    Output("kpi-countries", "children"),
    Output("kpi-duration",  "children"),
    Input("type-filter",    "value")
)
def update_kpis(selected_type):
    k = fetch_kpis()
    return (str(k["total"]), str(k["movies"]),
            str(k["shows"]), str(k["countries"]),
            str(k["avg_duration"]))


if __name__ == "__main__":
    app.run(debug=True, port=8050)
