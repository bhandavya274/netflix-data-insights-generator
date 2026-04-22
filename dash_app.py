import dash
from dash import html, dcc, Input, Output, dash_table
import requests

app = dash.Dash(__name__)


# ── FETCH FUNCTIONS ─────────────────────────────────────

def fetch_chart(endpoint):
    try:
        res = requests.get(f"http://127.0.0.1:8000/api/charts/{endpoint}",
                           timeout=10)
        return res.json()
    except Exception:
        return {}


def fetch_insights():
    try:
        res = requests.get("http://127.0.0.1:8000/api/insights", timeout=10)
        return res.json()["insights"]
    except Exception:
        return []


def fetch_kpis():
    try:
        res = requests.get("http://127.0.0.1:8000/api/kpis", timeout=10)
        return res.json()
    except Exception:
        return {"total": 0, "movies": 0, "shows": 0,
                "countries": 0, "avg_duration": 0}


def fetch_table():
    try:
        res = requests.get("http://127.0.0.1:8000/api/table", timeout=10)
        return res.json()
    except Exception:
        return []


def fetch_genres():
    try:
        res = requests.get("http://127.0.0.1:8000/api/genres", timeout=10)
        return res.json()["genres"]
    except Exception:
        return []


def fetch_countries():
    try:
        res = requests.get("http://127.0.0.1:8000/api/countries", timeout=10)
        return res.json()["countries"]
    except Exception:
        return []


def fetch_table_options(column):
    try:
        res = requests.get("http://127.0.0.1:8000/api/table", timeout=10)
        data = res.json()
        values = set()
        for row in data:
            val = row.get(column, 'Unknown')
            if val == 'Unknown':
                continue
            if column == 'country':
                for part in str(val).split(','):
                    values.add(part.strip())
            else:
                values.add(val)
        return list(values)
    except Exception:
        return []


# ── CARD / COMMON STYLES ────────────────────────────────

card = {
    "backgroundColor": "#0202017E",
    "padding": "20px 24px",
    "borderRadius": "10px",
    "flex": "1",
    "textAlign": "center",
    "border": "1px solid #333"
}

dropdown_style = {"color": "black", "backgroundColor": "white"}

section_style = {
    "padding": "20px",
    "backgroundColor": "#1a1a1a",
    "margin": "20px",
    "borderRadius": "10px",
    "border": "1px solid #333"
}

label_style = {
    "color": "#aaa",
    "fontSize": "12px",
    "marginBottom": "4px",
    "display": "block"
}


# ── LAYOUT ──────────────────────────────────────────────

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
                    style={"color": "#E50914", "margin": "0", "fontSize": "36px"}),
            html.P("Total Titles",
                   style={"color": "#aaa", "margin": "4px 0 0", "fontSize": "13px"})
        ], style=card),
        html.Div([
            html.H2(id="kpi-movies",
                    style={"color": "#E50914", "margin": "0", "fontSize": "36px"}),
            html.P("Movies",
                   style={"color": "#aaa", "margin": "4px 0 0", "fontSize": "13px"})
        ], style=card),
        html.Div([
            html.H2(id="kpi-shows",
                    style={"color": "#E50914", "margin": "0", "fontSize": "36px"}),
            html.P("TV Shows",
                   style={"color": "#aaa", "margin": "4px 0 0", "fontSize": "13px"})
        ], style=card),
        html.Div([
            html.H2(id="kpi-countries",
                    style={"color": "#E50914", "margin": "0", "fontSize": "36px"}),
            html.P("Countries",
                   style={"color": "#aaa", "margin": "4px 0 0", "fontSize": "13px"})
        ], style=card),
        html.Div([
            html.H2(id="kpi-duration",
                    style={"color": "#E50914", "margin": "0", "fontSize": "36px"}),
            html.P("Avg Movie Duration (mins)",
                   style={"color": "#aaa", "margin": "4px 0 0", "fontSize": "13px"})
        ], style=card),
    ], style={"display": "flex", "gap": "16px", "padding": "20px"}),

    # ── KEY INSIGHTS ───────────────────────────────────
    html.Div([
        html.H3("Key Insights",
                style={"color": "#E50914", "marginBottom": "12px"}),
        html.Ul([
            html.Li(i, style={"color": "white", "marginBottom": "8px",
                              "fontSize": "14px"})
            for i in fetch_insights()
        ], style={"columns": "2", "columnGap": "40px"})
    ], style={"padding": "20px 40px", "backgroundColor": "#1a1a1a",
              "margin": "20px", "borderRadius": "10px",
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

    # ── INTERACTIVE HISTOGRAM (type filter) ────────────
    html.Div([
        html.H3("Release Year Distribution (Interactive)",
                style={"textAlign": "center", "color": "#E50914",
                       "marginBottom": "12px"}),
        dcc.Dropdown(
            id="type-filter",
            options=[
                {"label": "All",      "value": "all"},
                {"label": "Movies",   "value": "Movie"},
                {"label": "TV Shows", "value": "TV Show"}
            ],
            value=["all"],
            multi=True,
            clearable=False,
            style={"width": "80%", "margin": "auto", **dropdown_style}
        ),
        dcc.Graph(id="histogram-chart")
    ], style=section_style),

    # ── GENRE HISTOGRAM (with COUNTRY filter) ──────────
    html.Div([
        html.H3("Release Year Distribution by Genre",
                style={"textAlign": "center", "color": "#E50914",
                       "marginBottom": "12px"}),

        html.Div([
            # Country dropdown (replaces content-type)
            html.Div([
                html.Label("Country", style=label_style),
                dcc.Dropdown(
                    id="genre-country-dropdown",
                    options=[{"label": "All Countries", "value": "all"}] +
                    [{"label": c, "value": c} for c in fetch_countries()],
                    value=["all"],
                    multi=True,
                    clearable=False,
                    placeholder="Select country/countries...",
                    style={"width": "100%", **dropdown_style}
                )
            ], style={"flex": "1"}),

            # Genre dropdown
            html.Div([
                html.Label("Genre", style=label_style),
                dcc.Dropdown(
                    id="genre-dropdown",
                    options=[{"label": "All Genres", "value": "all"}] +
                    [{"label": g, "value": g} for g in fetch_genres()],
                    value=["all"],
                    multi=True,
                    clearable=False,
                    placeholder="Select genre(s)...",
                    style={"width": "100%", **dropdown_style}
                )
            ], style={"flex": "2"}),

        ], style={"display": "flex", "gap": "16px",
                  "marginBottom": "16px", "alignItems": "flex-end"}),

        dcc.Graph(id="genre-histogram-chart")

    ], style=section_style),

    # ── WORLD MAP ──────────────────────────────────────
    html.Div([
        html.H3("Netflix Content by Country (World Map)",
                style={"color": "#E50914", "marginBottom": "12px",
                       "textAlign": "center"}),
        dcc.Graph(figure=fetch_chart("worldmap"))
    ], style=section_style),

    # ── DATA TABLE WITH MULTIPLE DROPDOWNS ─────────────
    html.Div([
        html.H3("Netflix Dataset Explorer",
                style={"color": "#E50914", "marginBottom": "8px"}),
        html.P("Filter, search and sort Netflix titles",
               style={"color": "#aaa", "fontSize": "13px",
                      "marginBottom": "16px"}),

        html.Div([
            # Type
            html.Div([
                html.Label("Type", style=label_style),
                dcc.Dropdown(
                    id="table-type-filter",
                    options=[{"label": "All",     "value": "All"},
                             {"label": "Movie",   "value": "Movie"},
                             {"label": "TV Show", "value": "TV Show"}],
                    value=["All"],
                    multi=True,
                    clearable=False,
                    style={"color": "black"}
                )
            ], style={"flex": "1"}),

            # Rating
            html.Div([
                html.Label("Rating", style=label_style),
                dcc.Dropdown(
                    id="table-rating-filter",
                    options=[{"label": "All", "value": "All"}] +
                    [{"label": r, "value": r}
                     for r in sorted(fetch_table_options('rating'))],
                    value=["All"],
                    multi=True,
                    clearable=False,
                    style={"color": "black"}
                )
            ], style={"flex": "1"}),

            # Country
            html.Div([
                html.Label("Country", style=label_style),
                dcc.Dropdown(
                    id="table-country-filter",
                    options=[{"label": "All", "value": "All"}] +
                    [{"label": c, "value": c}
                     for c in sorted(fetch_countries())],
                    value=["All"],
                    multi=True,
                    clearable=False,
                    style={"color": "black"}
                )
            ], style={"flex": "1"}),

            # Year
            html.Div([
                html.Label("Year", style=label_style),
                dcc.Dropdown(
                    id="table-year-filter",
                    options=[{"label": "All", "value": "All"}] +
                    [{"label": str(y), "value": str(y)}
                     for y in sorted(
                        fetch_table_options('release_year'),
                        reverse=True)],
                    value=["All"],
                    multi=True,
                    clearable=False,
                    style={"color": "black"}
                )
            ], style={"flex": "1"}),

        ], style={"display": "flex", "gap": "16px",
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
    ], style={"padding": "20px 40px", "backgroundColor": "#1a1a1a",
              "margin": "20px", "borderRadius": "10px",
              "border": "1px solid #333"}),

    # ── PDF DOWNLOAD ───────────────────────────────────
    html.Div([
        html.H3("Export Report",
                style={"color": "#E50914", "marginBottom": "8px",
                       "textAlign": "center"}),
        html.P("Download a full PDF report with KPIs, insights, and all charts.",
               style={"color": "#aaa", "fontSize": "13px",
                      "textAlign": "center", "marginBottom": "16px"}),
        html.Div([
            html.A(
                html.Button(
                    "⬇  Download PDF Report",
                    style={
                        "backgroundColor": "#E50914",
                        "color": "white",
                        "border": "none",
                        "padding": "12px 32px",
                        "fontSize": "15px",
                        "fontWeight": "bold",
                        "borderRadius": "6px",
                        "cursor": "pointer",
                        "letterSpacing": "0.5px"
                    }
                ),
                href="http://127.0.0.1:8000/api/report/pdf",
                target="_blank"
            )
        ], style={"textAlign": "center"})
    ], style={"padding": "24px 40px", "backgroundColor": "#1a1a1a",
              "margin": "20px", "borderRadius": "10px",
              "border": "1px solid #333"}),

], style={
    "fontFamily": "Arial",
    "backgroundColor": "#111111",
    "color": "white",
    "minHeight": "100vh"
})


# ── HELPERS ────────────────────────────────────────────

def _resolve_multi(value, all_sentinel="All"):
    if not value:
        return None
    lst = value if isinstance(value, list) else [value]
    if all_sentinel in lst:
        return None
    return lst


def _resolve_multi_lower(value, all_sentinel="all"):
    if not value:
        return None
    lst = value if isinstance(value, list) else [value]
    if all_sentinel in lst:
        return None
    return lst


# ── CALLBACKS ──────────────────────────────────────────

@app.callback(
    Output("kpi-total",     "children"),
    Output("kpi-movies",    "children"),
    Output("kpi-shows",     "children"),
    Output("kpi-countries", "children"),
    Output("kpi-duration",  "children"),
    Input("type-filter",    "value")
)
def update_kpis(_):
    k = fetch_kpis()
    return (str(k["total"]), str(k["movies"]),
            str(k["shows"]), str(k["countries"]),
            str(k["avg_duration"]))


@app.callback(
    Output("histogram-chart", "figure"),
    Input("type-filter", "value")
)
def update_histogram(selected_types):
    types = _resolve_multi_lower(selected_types, all_sentinel="all")
    if types is None or "all" in (types or []):
        url = "http://127.0.0.1:8000/api/charts/release-year-histogram?type=all"
    else:
        url = f"http://127.0.0.1:8000/api/charts/release-year-histogram?type={types[0]}"
    res = requests.get(url, timeout=10)
    return res.json()


@app.callback(
    Output("genre-histogram-chart", "figure"),
    Input("genre-dropdown",         "value"),
    Input("genre-country-dropdown", "value")   # ← was genre-type-dropdown
)
def update_genre_histogram(selected_genres, selected_countries):
    genres = _resolve_multi_lower(selected_genres,    all_sentinel="all")
    countries = _resolve_multi_lower(selected_countries, all_sentinel="all")

    genre_param = ",".join(genres) if genres else "all"
    country_param = ",".join(countries) if countries else "all"

    url = (f"http://127.0.0.1:8000/api/charts/genre-histogram"
           f"?genre={genre_param}&country={country_param}")
    res = requests.get(url, timeout=10)
    return res.json()


@app.callback(
    Output("data-table", "data"),
    Input("table-type-filter",    "value"),
    Input("table-rating-filter",  "value"),
    Input("table-country-filter", "value"),
    Input("table-year-filter",    "value")
)
def filter_table(type_val, rating_val, country_val, year_val):
    try:
        res = requests.get("http://127.0.0.1:8000/api/table", timeout=10)
        data = res.json()

        types = _resolve_multi(type_val)
        ratings = _resolve_multi(rating_val)
        countries = _resolve_multi(country_val)
        years = _resolve_multi(year_val)

        if types:
            data = [r for r in data if r['type'] in types]
        if ratings:
            data = [r for r in data if r['rating'] in ratings]
        if countries:
            data = [r for r in data
                    if any(c in [p.strip() for p in str(r['country']).split(',')]
                           for c in countries)]
        if years:
            data = [r for r in data
                    if str(r['release_year']) in years]

        return data
    except Exception:
        return []


if __name__ == "__main__":
    app.run(debug=True, port=8050)
