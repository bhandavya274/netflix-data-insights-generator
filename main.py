from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import plotly.io as pio
import json
import pandas as pd
from charts import (content_type_chart, ratings_chart,
                    top_countries_chart, release_trend_chart,
                    release_year_histogram, world_map_chart)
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
