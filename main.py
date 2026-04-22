from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import plotly.io as pio
import json
import pandas as pd
from typing import List, Optional
import io

from charts import (content_type_chart, ratings_chart,
                    top_countries_chart, release_trend_chart,
                    release_year_histogram, world_map_chart,
                    genre_release_histogram)
from insights import generate_insights

app = FastAPI()

df = pd.read_csv("netflixc.csv")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Netflix Insights API is running"}


@app.get("/api/charts/content-type")
def content_type():
    return json.loads(pio.to_json(content_type_chart()))


@app.get("/api/charts/ratings")
def ratings():
    return json.loads(pio.to_json(ratings_chart()))


@app.get("/api/charts/countries")
def countries():
    return json.loads(pio.to_json(top_countries_chart()))


@app.get("/api/charts/release-trend")
def release_trend():
    return json.loads(pio.to_json(release_trend_chart()))


@app.get("/api/insights")
def insights():
    return {"insights": generate_insights(df)}


@app.get("/api/charts/release-year-histogram")
def release_year_hist(type: str = "all"):
    filtered_df = df if type == "all" else df[df["type"] == type]
    return json.loads(pio.to_json(release_year_histogram(filtered_df)))


@app.get("/api/kpis")
def kpis():
    total = int(len(df))
    movies = int(len(df[df['type'] == 'Movie']))
    shows = int(len(df[df['type'] == 'TV Show']))
    countries = int(df['country'].nunique())
    avg_duration = pd.to_numeric(
        df[df['type'] == 'Movie']['duration']
        .str.replace(' min', '', regex=False),
        errors='coerce'
    ).mean()
    return {
        "total": total,
        "movies": movies,
        "shows": shows,
        "countries": countries,
        "avg_duration": round(float(avg_duration), 1)
    }


@app.get("/api/table")
def table():
    cols = ['title', 'type', 'country',
            'release_year', 'rating', 'listed_in']
    data = df[cols].fillna('Unknown')
    return data.to_dict('records')


@app.get("/api/charts/worldmap")
def worldmap():
    return json.loads(pio.to_json(world_map_chart()))


@app.get("/api/charts/genre-histogram")
def genre_histogram(
    genre: Optional[str] = Query(default="all"),
    country: Optional[str] = Query(default="all")   # ← was content_type
):
    """
    Accepts genre and country as comma-separated strings for
    multi-select support (e.g. genre=Action,Drama&country=India,USA)
    """
    genre_val = genre.split(",") if genre and genre != "all" else "all"
    country_val = country.split(",") if country and country != "all" else "all"

    return json.loads(pio.to_json(
        genre_release_histogram(df.copy(), genre_val, country_val)
    ))


@app.get("/api/genres")
def get_genres():
    genres = df['listed_in'].dropna().str.split(', ').explode().str.strip()
    genre_list = sorted(genres.unique().tolist())
    return {"genres": genre_list}


@app.get("/api/countries")
def get_countries():
    """Returns every country as an individual entry (no combined strings)."""
    countries = (
        df['country']
        .dropna()
        .str.split(', ')
        .explode()
        .str.strip()
    )
    country_list = sorted(countries.unique().tolist())
    return {"countries": country_list}


# ── PDF REPORT ENDPOINT ─────────────────────────────────────────────────────
# Uses matplotlib (no Chrome/kaleido needed) + reportlab for PDF assembly.

def _mpl_chart_png(draw_fn, *args, **kwargs) -> bytes:
    """
    Calls draw_fn(*args, **kwargs) which must return a matplotlib Figure,
    saves it to a PNG in-memory buffer and returns the raw bytes.
    """
    import matplotlib
    matplotlib.use("Agg")          # headless – no display required
    fig = draw_fn(*args, **kwargs)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130)
    buf.seek(0)
    import matplotlib.pyplot as plt
    plt.close(fig)
    return buf.read()


def _mpl_pie(title: str, labels, values, colors_list) -> "matplotlib.figure.Figure":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("#1a1a1a")
    ax.set_facecolor("#1a1a1a")
    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=colors_list,
        autopct="%1.1f%%", startangle=140,
        textprops={"color": "white", "fontsize": 11}
    )
    for at in autotexts:
        at.set_color("white")
    ax.set_title(title, color="#E50914", fontsize=13, pad=12)
    return fig


def _mpl_bar_h(title: str, x_vals, y_vals, xlabel: str) -> "matplotlib.figure.Figure":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    fig, ax = plt.subplots(figsize=(7, 4))
    fig.patch.set_facecolor("#1a1a1a")
    ax.set_facecolor("#1a1a1a")
    cmap = plt.cm.Blues
    norm_vals = np.array(x_vals, dtype=float)
    if norm_vals.max() > 0:
        norm_vals = norm_vals / norm_vals.max()
    bar_colors = [cmap(0.3 + 0.7 * v) for v in norm_vals]
    bars = ax.barh(y_vals, x_vals, color=bar_colors)
    ax.set_xlabel(xlabel, color="#aaaaaa")
    ax.set_title(title, color="#E50914", fontsize=13)
    ax.tick_params(colors="white")
    for spine in ax.spines.values():
        spine.set_edgecolor("#333333")
    ax.xaxis.label.set_color("#aaaaaa")
    fig.tight_layout()
    return fig


def _mpl_bar_v(title: str, x_vals, y_vals, xlabel: str, ylabel: str) -> "matplotlib.figure.Figure":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor("#1a1a1a")
    ax.set_facecolor("#1a1a1a")
    cmap = plt.cm.Reds
    norm_vals = np.array(y_vals, dtype=float)
    if norm_vals.max() > 0:
        norm_vals = norm_vals / norm_vals.max()
    bar_colors = [cmap(0.3 + 0.7 * v) for v in norm_vals]
    ax.bar(x_vals, y_vals, color=bar_colors)
    ax.set_xlabel(xlabel, color="#aaaaaa")
    ax.set_ylabel(ylabel, color="#aaaaaa")
    ax.set_title(title, color="#E50914", fontsize=13)
    ax.tick_params(colors="white", rotation=45)
    for spine in ax.spines.values():
        spine.set_edgecolor("#333333")
    fig.tight_layout()
    return fig


def _mpl_line(title: str, x_vals, y_vals) -> "matplotlib.figure.Figure":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor("#1a1a1a")
    ax.set_facecolor("#1a1a1a")
    ax.plot(x_vals, y_vals, color="#E50914",
            marker="o", markersize=3, linewidth=2)
    ax.set_xlabel("Year", color="#aaaaaa")
    ax.set_ylabel("Count", color="#aaaaaa")
    ax.set_title(title, color="#E50914", fontsize=13)
    ax.tick_params(colors="white")
    for spine in ax.spines.values():
        spine.set_edgecolor("#333333")
    ax.xaxis.get_major_formatter().set_useOffset(False)
    fig.tight_layout()
    return fig


def _mpl_histogram(title: str, years) -> "matplotlib.figure.Figure":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor("#1a1a1a")
    ax.set_facecolor("#1a1a1a")
    ax.hist(years, bins=20, color="#E50914", edgecolor="#111111")
    ax.set_xlabel("Release Year", color="#aaaaaa")
    ax.set_ylabel("Count", color="#aaaaaa")
    ax.set_title(title, color="#E50914", fontsize=13)
    ax.tick_params(colors="white")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{int(x)}"))
    for spine in ax.spines.values():
        spine.set_edgecolor("#333333")
    fig.tight_layout()
    return fig


@app.get("/api/report/pdf")
def download_pdf_report():
    """
    Generates a PDF report with KPIs, insights, and charts.
    Only requires: reportlab + matplotlib (no Chrome/kaleido needed).
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Image as RLImage, Table, TableStyle,
                                        HRFlowable, PageBreak)
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER

        W, H = A4
        RED = colors.HexColor("#E50914")
        LGRAY = colors.HexColor("#aaaaaa")

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('RTitle', parent=styles['Title'],
                                     textColor=RED, fontSize=24, spaceAfter=4, alignment=TA_CENTER)
        sub_style = ParagraphStyle('RSub', parent=styles['Normal'],
                                   textColor=LGRAY, fontSize=10, spaceAfter=14, alignment=TA_CENTER)
        h2_style = ParagraphStyle('RH2', parent=styles['Heading2'],
                                  textColor=RED, fontSize=13, spaceBefore=12, spaceAfter=4)
        body_style = ParagraphStyle('RBody', parent=styles['Normal'],
                                    textColor=colors.HexColor("#333333"), fontSize=9, spaceAfter=3)
        bullet_style = ParagraphStyle('RBullet', parent=styles['Normal'],
                                      textColor=colors.HexColor("#333333"), fontSize=9,
                                      spaceAfter=3, leftIndent=14, bulletText="•")

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm,   bottomMargin=2*cm)
        story = []

        # ── helper: embed a PNG bytes blob into the story ────────────────
        def embed(png_bytes: bytes, w_cm=15, h_cm=8):
            img_buf = io.BytesIO(png_bytes)
            story.append(RLImage(img_buf, width=w_cm*cm, height=h_cm*cm))
            story.append(Spacer(1, 0.25*cm))

        # ── Cover ────────────────────────────────────────────────────────
        story.append(Spacer(1, 1.5*cm))
        story.append(Paragraph("Netflix Data Insights", title_style))
        story.append(Paragraph("Dashboard Report", sub_style))
        story.append(HRFlowable(width="100%", thickness=1,
                     color=RED, spaceAfter=14))

        # ── KPI table ───────────────────────────────────────────────────
        story.append(Paragraph("Key Performance Indicators", h2_style))
        kpi_data = kpis()
        kpi_rows = [
            ["Metric", "Value"],
            ["Total Titles",             str(kpi_data["total"])],
            ["Movies",                   str(kpi_data["movies"])],
            ["TV Shows",                 str(kpi_data["shows"])],
            ["Countries Represented",    str(kpi_data["countries"])],
            ["Avg Movie Duration (min)",  str(kpi_data["avg_duration"])],
        ]
        tbl = Table(kpi_rows, colWidths=[10*cm, 6*cm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, 0), RED),
            ('TEXTCOLOR',     (0, 0), (-1, 0), colors.white),
            ('FONTNAME',      (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE',      (0, 0), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.HexColor("#f5f5f5"), colors.white]),
            ('GRID',          (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
            ('ALIGN',         (1, 0), (1, -1), 'CENTER'),
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING',    (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 0.4*cm))

        # ── Insights ────────────────────────────────────────────────────
        story.append(Paragraph("Key Insights", h2_style))
        for insight in generate_insights(df):
            story.append(Paragraph(str(insight), bullet_style))
        story.append(Spacer(1, 0.3*cm))

        # ── Charts ──────────────────────────────────────────────────────
        story.append(PageBreak())
        story.append(Paragraph("Charts &amp; Visualisations", h2_style))

        # 1. Movies vs TV Shows (pie)
        story.append(Paragraph("Content Type Distribution", body_style))
        type_counts = df['type'].value_counts()
        embed(_mpl_chart_png(_mpl_pie,
                             "Movies vs TV Shows",
                             type_counts.index.tolist(),
                             type_counts.values.tolist(),
                             ["#E50914", "#564d4d"]
                             ), w_cm=13, h_cm=7)

        # 2. Ratings bar chart
        story.append(Paragraph("Ratings Distribution", body_style))
        rating_counts = df['rating'].value_counts()
        embed(_mpl_chart_png(_mpl_bar_v,
                             "Ratings Distribution",
                             rating_counts.index.tolist(),
                             rating_counts.values.tolist(),
                             "Rating", "Count"
                             ))

        story.append(PageBreak())

        # 3. Top 10 countries horizontal bar
        story.append(Paragraph("Top 10 Countries", body_style))
        country_counts = df['country'].value_counts().head(10)
        embed(_mpl_chart_png(_mpl_bar_h,
                             "Top 10 Countries",
                             country_counts.values.tolist(),
                             country_counts.index.tolist(),
                             "Count"
                             ))

        # 4. Release trend line
        story.append(Paragraph("Content Release Trend", body_style))
        year_counts = df['release_year'].value_counts().sort_index()
        embed(_mpl_chart_png(_mpl_line,
                             "Content Release Trend",
                             year_counts.index.tolist(),
                             year_counts.values.tolist()
                             ))

        story.append(PageBreak())

        # 5. Release year histogram
        story.append(Paragraph("Release Year Distribution", body_style))
        years = pd.to_numeric(df['release_year'],
                              errors='coerce').dropna().astype(int)
        embed(_mpl_chart_png(_mpl_histogram,
                             "Release Year Distribution",
                             years.tolist()
                             ))

        # ── Build PDF ────────────────────────────────────────────────────
        doc.build(story)
        buf.seek(0)

        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    "attachment; filename=netflix_insights_report.pdf"
            }
        )

    except Exception as e:
        import traceback
        return {"error": str(e), "detail": traceback.format_exc()}
