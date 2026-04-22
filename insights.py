import pandas as pd
df = pd.read_csv("netflixc.csv")


def generate_insights(df):
    insights = []

    # BASIC INSIGHTS

    insights.append(
        f"Most common type is {df['type'].value_counts().idxmax()}")
    insights.append(f"Top country is {df['country'].value_counts().idxmax()}")
    insights.append(
        f"Peak content year is {df['release_year'].value_counts().idxmax()}")
    insights.append(
        f"Most common rating is {df['rating'].value_counts().idxmax()}")

    # DURATION ANALYSIS

    temp_df = df.copy()
    temp_df['duration_num'] = temp_df['duration'].str.extract(
        r'(\d+)').astype(float)

    avg_movie = temp_df[temp_df['type'] == 'Movie']['duration_num'].mean()
    max_movie = temp_df[temp_df['type'] == 'Movie']['duration_num'].max()

    insights.append(f"Average movie duration is {avg_movie:.1f} minutes")
    insights.append(f"Longest movie duration is {max_movie:.0f} minutes")

    # GENRE INSIGHTS

    genres = df['listed_in'].str.split(',').explode().str.strip()
    top_genre = genres.value_counts().idxmax()
    insights.append(f"Most popular genre is {top_genre}")

    # COUNTRY DIVERSITY

    num_countries = df['country'].nunique()
    insights.append(f"Content is produced across {num_countries} countries")

    top_3_countries = df['country'].value_counts().head(3).index.tolist()
    insights.append(
        f"Top 3 contributing countries are {', '.join(top_3_countries)}")

    # YEAR / TREND ANALYSIS

    year_counts = df['release_year'].value_counts().sort_index()
    latest_year = df['release_year'].max()
    oldest_year = df['release_year'].min()

    insights.append(f"Content ranges from {oldest_year} to {latest_year}")

    peak_year = year_counts.idxmax()
    if peak_year > 2015:
        insights.append("Content production surged significantly after 2015")

    # MOVIE vs TV SHOW TREND

    type_year = df.groupby(['type', 'release_year']
                           ).size().unstack(fill_value=0)

    if 'Movie' in type_year.index and 'TV Show' in type_year.index:
        recent_movies = type_year.loc['Movie'].tail(5).sum()
        recent_tv = type_year.loc['TV Show'].tail(5).sum()

        if recent_tv > recent_movies:
            insights.append(
                "TV Shows have grown faster than Movies in recent years")
        else:
            insights.append("Movies still dominate recent content production")

    # RATING DISTRIBUTION

    rating_dist = df['rating'].value_counts(normalize=True) * 100
    top_rating = rating_dist.idxmax()

    if rating_dist[top_rating] > 40:
        insights.append(
            f"Majority of content is rated {top_rating}, indicating target audience preference")

    # ACTOR INSIGHTS

    if 'cast' in df.columns:
        actors = df['cast'].dropna().str.split(',').explode().str.strip()
        top_actor = actors.value_counts().idxmax()
        insights.append(f"Most frequently appearing actor is {top_actor}")

    # DIRECTOR INSIGHTS

    if 'director' in df.columns:
        directors = df['director'].dropna().str.split(
            ',').explode().str.strip()
        top_director = directors.value_counts().idxmax()
        insights.append(f"Most frequent director is {top_director}")

    return insights


# Print insights
for i in generate_insights(df):
    print(i)
