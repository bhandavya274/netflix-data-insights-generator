import pandas as pd
import plotly.express as px

df = pd.read_csv("netflixc.csv")


def content_type_chart():
    count = df['type'].value_counts().reset_index()
    count.columns = ['type', 'count']
    fig = px.pie(count, names='type', values='count',
                 title='Movies vs TV Shows',
                 template='plotly_dark',
                 color_discrete_sequence=['#E50914', '#564d4d'])
    return fig


def ratings_chart():
    count = df['rating'].value_counts().reset_index()
    count.columns = ['rating', 'count']
    fig = px.bar(count, x='rating', y='count',
                 title='Ratings Distribution',
                 template='plotly_dark',
                 color='count',
                 color_continuous_scale='Reds')
    return fig


def top_countries_chart():
    count = df['country'].value_counts().head(10).reset_index()
    count.columns = ['country', 'count']
    fig = px.bar(count, x='count', y='country',
                 orientation='h',
                 title='Top 10 Countries',
                 template='plotly_dark',
                 color='count',
                 color_continuous_scale='Blues')
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    return fig


def release_trend_chart():
    count = df['release_year'].value_counts().sort_index().reset_index()
    count.columns = ['year', 'count']
    fig = px.line(count, x='year', y='count',
                  title='Content Release Trend',
                  template='plotly_dark',
                  markers=True)
    return fig


def release_year_histogram(df):
    data = df.copy()
    data['release_year'] = pd.to_numeric(
        data['release_year'], errors='coerce').dropna().astype(int)

    fig = px.histogram(
        data,
        x="release_year",
        nbins=20,
        title="Release Year Distribution",
        template='plotly_dark',
        color_discrete_sequence=["#E50914"]
    )
    fig.update_layout(
        xaxis_title='Release Year',
        yaxis_title='Count',
        bargap=0.1,
        xaxis=dict(tickformat="d")
    )
    return fig


def world_map_chart():
    countries = df['country'].dropna().str.split(', ').explode().str.strip()
    count = countries.value_counts().reset_index()
    count.columns = ['country', 'count']

    fig = px.choropleth(
        count,
        locations='country',
        locationmode='country names',
        color='count',
        title='Netflix Content by Country',
        template='plotly_dark',
        color_continuous_scale='Reds',
        hover_name='country',
        hover_data={'count': True}
    )
    fig.update_layout(
        geo=dict(
            bgcolor='#111111',
            showframe=False,
            showcoastlines=True,
            projection_type='natural earth'
        ),
        margin={"r": 0, "t": 40, "l": 0, "b": 0},
        height=500
    )
    return fig


def genre_release_histogram(df, genre=None, country=None):
    """
    Release-year histogram filtered by genre and/or country.

    Parameters
    ----------
    df      : source DataFrame
    genre   : genre string or list of genre strings (or None / 'all')
    country : country string or list of country strings (or None / 'all')
    """
    data = df.copy()

    # ── country filter ───────────────────────────────────────────────────
    if country and country != 'all':
        countries = country if isinstance(country, list) else [country]
        # explode multi-country cells and filter
        data['country'] = data['country'].fillna('')
        data = data[
            data['country'].apply(
                lambda x: any(
                    c.strip() in [p.strip() for p in x.split(',')]
                    for c in countries
                )
            )
        ]

    # ── explode genres ───────────────────────────────────────────────────
    data['listed_in'] = data['listed_in'].str.split(', ')
    data = data.explode('listed_in')
    data = data.rename(columns={'listed_in': 'genre'})

    # ── genre filter ─────────────────────────────────────────────────────
    if genre and genre != 'all':
        genres = genre if isinstance(genre, list) else [genre]
        data = data[data['genre'].isin(genres)]

    # cast release_year to int
    data['release_year'] = pd.to_numeric(
        data['release_year'], errors='coerce').dropna().astype(int)

    # ── build a readable title ───────────────────────────────────────────
    genre_label = (', '.join(genre) if isinstance(genre, list)
                   else genre) if genre and genre != 'all' else 'All Genres'
    country_label = (', '.join(country) if isinstance(country, list)
                     else country) if country and country != 'all' else 'All Countries'

    fig = px.histogram(
        data,
        x='release_year',
        nbins=20,
        title=f'Release Year Distribution — {genre_label} | {country_label}',
        template='plotly_dark',
        color_discrete_sequence=['#E50914']
    )
    fig.update_layout(
        xaxis_title='Release Year',
        yaxis_title='Count',
        bargap=0.1,
        xaxis=dict(tickformat="d")
    )
    return fig
