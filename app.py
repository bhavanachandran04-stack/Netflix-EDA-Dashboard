import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Netflix EDA Dashboard", page_icon="🎬", layout="wide")
st.title("🎬 Netflix Movies and TV Shows Dashboard")
st.caption("Exploratory Data Analysis of Netflix content")

@st.cache_data
def load_data():
    return pd.read_csv("netflix_cleaned.csv")

try:
    df = load_data()
except FileNotFoundError:
    st.error("netflix_cleaned.csv file not found. Keep it in the same folder as app.py.")
    st.stop()

# Sidebar filters
st.sidebar.header("Dashboard Filters")
types = sorted(df["type"].dropna().unique().tolist())
selected_types = st.sidebar.multiselect("Content Type", types, default=types)
min_year, max_year = int(df["release_year"].min()), int(df["release_year"].max())
year_range = st.sidebar.slider("Release Year", min_year, max_year, (min_year, max_year))

filtered = df[df["type"].isin(selected_types) & df["release_year"].between(*year_range)]

# KPI cards
c1, c2, c3 = st.columns(3)
c1.metric("Total Titles", f"{len(filtered):,}")
c2.metric("Movies", f"{(filtered['type'] == 'Movie').sum():,}")
c3.metric("TV Shows", f"{(filtered['type'] == 'TV Show').sum():,}")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Movies vs TV Shows")
    counts = filtered["type"].value_counts().rename_axis("Content Type").reset_index(name="Titles")
    if not counts.empty:
        st.plotly_chart(px.pie(counts, names="Content Type", values="Titles", hole=.4), use_container_width=True)

with right:
    st.subheader("Release Year Trend")
    years = filtered["release_year"].value_counts().sort_index().rename_axis("Year").reset_index(name="Titles")
    st.plotly_chart(px.line(years, x="Year", y="Titles", markers=True), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Top 10 Countries")
    countries = filtered["country"].fillna("Unknown").str.split(", ").explode()
    countries = countries[countries.ne("Unknown")]
    top_countries = countries.value_counts().head(10).rename_axis("Country").reset_index(name="Titles")
    st.plotly_chart(px.bar(top_countries, x="Titles", y="Country", orientation="h"), use_container_width=True)
with right:
    st.subheader("Top 10 Genres")
    genres = filtered["listed_in"].dropna().str.split(", ").explode()
    top_genres = genres.value_counts().head(10).rename_axis("Genre").reset_index(name="Titles")
    st.plotly_chart(px.bar(top_genres, x="Titles", y="Genre", orientation="h"), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Content Ratings")
    ratings = filtered["rating"].fillna("Unknown").value_counts().head(10).rename_axis("Rating").reset_index(name="Titles")
    st.plotly_chart(px.bar(ratings, x="Rating", y="Titles"), use_container_width=True)
with right:
    st.subheader("Movie Duration (minutes)")
    movies = filtered.loc[filtered["type"].eq("Movie"), "duration"]
    duration = pd.to_numeric(movies.astype(str).str.extract(r"(\d+)")[0], errors="coerce").dropna()
    if not duration.empty:
        st.plotly_chart(px.histogram(x=duration, nbins=30, labels={"x":"Minutes", "y":"Movies"}), use_container_width=True)
        st.caption(f"Average movie duration: {duration.mean():.2f} minutes")
    else:
        st.info("No movie duration data for the selected filters.")

st.subheader("TV Show Seasons")
shows = filtered.loc[filtered["type"].eq("TV Show"), "duration"]
seasons = pd.to_numeric(shows.astype(str).str.extract(r"(\d+)")[0], errors="coerce").dropna()
if not seasons.empty:
    season_counts = seasons.value_counts().sort_index().rename_axis("Seasons").reset_index(name="TV Shows")
    st.plotly_chart(px.bar(season_counts, x="Seasons", y="TV Shows"), use_container_width=True)
else:
    st.info("No TV show season data for the selected filters.")

with st.expander("View filtered dataset"):
    st.dataframe(filtered, use_container_width=True)
    st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), "netflix_filtered.csv", "text/csv")

st.success("Dashboard loaded successfully.")
