# 🎬 Netflix Data Insights Dashboard
### Netflix Dataset Analysis Dashboard

A full-stack data analytics web application that automatically generates insights and interactive visualizations from the Netflix dataset using Python, FastAPI, and Dash — with a one-click PDF report export.

---

## 📌 Project Overview

This project performs automated exploratory data analysis (EDA) on the Netflix dataset. It cleans and processes raw data using Pandas, generates interactive charts using Plotly, exposes all data and charts via a FastAPI REST backend, and renders a fully interactive live dashboard in the browser using Dash — all in Python, with no JavaScript written.

The entire pipeline is automated — the user simply opens the browser and all insights, KPI metrics, charts, world map, genre histogram, and data table are generated automatically from the raw Netflix CSV data. A full PDF report can be downloaded directly from the dashboard with a single click.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Data Cleaning | Python, Pandas | Clean and process raw Netflix CSV |
| Interactive Charts | Plotly | Generate interactive visualizations |
| PDF Charts | Matplotlib | Headless chart rendering for PDF (no Chrome needed) |
| PDF Layout | ReportLab | Assemble KPIs, insights and charts into a PDF |
| Backend API | FastAPI | Serve data and charts as REST API |
| Frontend Dashboard | Dash | Render interactive dashboard in browser |
| Callbacks | Dash Callbacks | Make charts reactive to user input |

---

## 📁 Project Structure

```
netflix-dashboard/
├── main.py          ← FastAPI backend — serves all API endpoints + PDF export
├── dash_app.py      ← Dash frontend — renders dashboard in browser
├── charts.py        ← All Plotly chart builder functions
├── insights.py      ← Auto-generated insight functions using Pandas
├── netflixc.csv     ← Cleaned Netflix dataset
└── README.md        ← Project documentation
```

---

## 📊 Dashboard Features

### KPI Cards
- Total titles count
- Total movies count
- Total TV shows count
- Number of countries represented
- Average movie duration in minutes

### Auto-Generated Insights
All insights are generated automatically using Pandas — no hardcoding:
- Most common content type
- Top producing country
- Peak content release year
- Most common rating
- Average and longest movie duration
- Most popular genre
- Content range (years)
- Top 3 contributing countries
- Content growth trend after 2015
- Most frequent actor and director

### Interactive Charts
| Chart | Type | Description |
|---|---|---|
| Movies vs TV Shows | Pie Chart | Distribution of content types |
| Ratings Distribution | Bar Chart | Count of each rating category |
| Top 10 Countries | Horizontal Bar | Countries producing the most content |
| Content Release Trend | Line Chart | Content released over the years |
| Release Year Distribution | Histogram | Interactive — filters by Movie / TV Show |
| Genre Release Histogram | Histogram | Interactive — filters by Genre and Country |
| Netflix Content by Country | Choropleth Map | World map colored by content count |

### Netflix Dataset Explorer
- Interactive data table with full dataset
- Filter by Type, Rating, Country, and Year simultaneously
- Multi-select dropdowns for all filters
- Sort by multiple columns simultaneously
- Search any column with native operators
- Paginated — 10 rows per page

### PDF Report Export
- One-click download from the dashboard
- Includes KPI table, all insights, and all charts
- Generated with Matplotlib + ReportLab — no Chrome or kaleido required

### REST API with Auto Docs
- 14 API endpoints built with FastAPI
- Auto-generated Swagger UI documentation at `/docs`
- All charts served as JSON — frontend-agnostic

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.9+

### Step 1 — Clone the project
```bash
git clone https://github.com/your-username/netflix-data-insights-dashboard.git
cd netflix-data-insights-dashboard
```

### Step 2 — Install dependencies
```bash
pip install fastapi uvicorn dash pandas plotly matplotlib reportlab requests
```

### Step 3 — Add dataset
Place the cleaned CSV file as `netflixc.csv` in the project root folder.

You can download the Netflix Movies and TV Shows dataset from Kaggle:

https://www.kaggle.com/datasets/shivamb/netflix-shows

### Step 4 — Run FastAPI backend (Terminal 1)
```bash
uvicorn main:app --reload --port 8000
```

Wait until you see:
```
INFO: Application startup complete.
```

### Step 5 — Run Dash frontend (Terminal 2)
```bash
python dash_app.py
```

### Step 6 — Open in browser
```
Dashboard        →  http://127.0.0.1:8050
API Docs         →  http://127.0.0.1:8000/docs
API Health Check →  http://127.0.0.1:8000
PDF Report       →  http://127.0.0.1:8000/api/report/pdf
```

> ⚠️ Always start the **FastAPI backend first**. Dash calls the API on startup to populate dropdowns and static charts.

---

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| GET | `/api/kpis` | Returns KPI numbers |
| GET | `/api/insights` | Returns auto-generated insights |
| GET | `/api/table` | Returns full dataset as JSON |
| GET | `/api/genres` | Returns sorted list of unique genres |
| GET | `/api/countries` | Returns individual countries (exploded) |
| GET | `/api/charts/content-type` | Movies vs TV Shows pie chart |
| GET | `/api/charts/ratings` | Ratings distribution bar chart |
| GET | `/api/charts/countries` | Top 10 countries bar chart |
| GET | `/api/charts/release-trend` | Content release trend line chart |
| GET | `/api/charts/release-year-histogram` | Histogram filterable by `?type=` |
| GET | `/api/charts/genre-histogram` | Histogram filterable by `?genre=` and `?country=` |
| GET | `/api/charts/worldmap` | World map choropleth chart |
| GET | `/api/report/pdf` | Download full PDF report (streaming) |
| GET | `/docs` | Auto-generated Swagger API documentation |

### Example API Response — `/api/kpis`
```json
{
  "total": 8807,
  "movies": 6131,
  "shows": 2676,
  "countries": 112,
  "avg_duration": 99.6
}
```

### Example API Response — `/api/insights`
```json
{
  "insights": [
    "Most common type is Movie",
    "Top country is United States",
    "Peak content year is 2018",
    "Most common rating is TV-MA",
    "Average movie duration is 99.6 minutes"
  ]
}
```

---

## 🏗️ Architecture

```
Netflix CSV
      ↓
Pandas (data cleaning + processing)
      ↓
FastAPI Backend (port 8000)
  ├── /api/insights        → Pandas-generated insight strings
  ├── /api/kpis            → Pandas-computed metrics
  ├── /api/table           → Full dataset as JSON
  ├── /api/genres          → Unique exploded genre list
  ├── /api/countries       → Unique exploded country list
  ├── /api/charts/*        → Plotly charts as JSON
  └── /api/report/pdf      → Matplotlib + ReportLab PDF stream
      ↓
Dash Frontend (port 8050)
  ├── KPI Cards            → fetched from /api/kpis
  ├── Insights Panel       → fetched from /api/insights
  ├── Static Charts        → fetched from /api/charts/*
  ├── Release Histogram    → updates via @app.callback (type filter)
  ├── Genre Histogram      → updates via @app.callback (genre + country filter)
  ├── World Map            → fetched from /api/charts/worldmap
  ├── Data Table           → fetched from /api/table + client-side filtering
  └── PDF Download Button  → calls /api/report/pdf
      ↓
User sees interactive dashboard in browser
```

---

## 🎯 How Dash Callbacks Work

The interactive histograms use Dash callbacks. For example, the genre histogram:

```python
@app.callback(
    Output("genre-histogram-chart", "figure"),
    Input("genre-dropdown", "value"),
    Input("genre-country-dropdown", "value")
)
def update_genre_histogram(selected_genres, selected_countries):
    genre_param   = ",".join(selected_genres)    if selected_genres    else "all"
    country_param = ",".join(selected_countries) if selected_countries else "all"
    url = f"http://127.0.0.1:8000/api/charts/genre-histogram?genre={genre_param}&country={country_param}"
    res = requests.get(url)
    return res.json()
```

When the user selects a genre or country from the dropdowns:
1. Dash detects the Input change
2. Calls the callback function with the new values
3. Function calls FastAPI with filter parameters
4. FastAPI filters data using Pandas and returns a new chart
5. Dash updates the histogram instantly — no page refresh

---

## 📄 PDF Export — How It Works

The PDF is generated entirely server-side without any browser dependency:

```
/api/report/pdf
      ↓
Matplotlib (Agg backend)
  └── Draws each chart to an in-memory PNG buffer
      ↓
ReportLab
  └── Assembles KPI table + insights + chart images into A4 PDF
      ↓
StreamingResponse → browser triggers file download
```

> Kaleido v1+ requires Google Chrome on the server. Matplotlib with the `Agg` backend is fully headless — no system dependencies beyond pip packages.

---

## 👨‍💻 Author

**Your Name**

Netflix Data Insights Dashboard — Project

Built with Python, FastAPI, Dash, Plotly, Matplotlib, ReportLab, and Pandas