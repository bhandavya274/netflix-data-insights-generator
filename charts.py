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
    fig = px.histogram(
        df,
        x="release_year",
        nbins=20,
        title="Release Year Distribution",
        template='plotly_dark',
        color_discrete_sequence=["#E50914"]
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
