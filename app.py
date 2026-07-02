import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_option_menu import option_menu
import plotly.express as px
import random

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Artist Analytics Studio",
    page_icon="🎨",
    layout="wide"
)

# ---------------- CSS ----------------
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ---------------- DATA ----------------
df = pd.read_csv("Artist.csv")

# Fix numeric issues (IMPORTANT)
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
df["Experience_Years"] = pd.to_numeric(df["Experience_Years"], errors="coerce")
df["Artworks_Sold"] = pd.to_numeric(df["Artworks_Sold"], errors="coerce")

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.image("assets/logo.png", width=120)
    st.title("🎨 Artist Studio")

    page = option_menu(
        menu_title="Navigation",
        options=["Home", "Charts", "Insights", "Export"],
        icons=["house", "bar-chart", "lightbulb", "download"],
        default_index=0
    )

    st.markdown("---")

    art_type = st.selectbox("Art Type", ["All"] + sorted(df["Art_Type"].dropna().unique()))
    country = st.selectbox("Country", ["All"] + sorted(df["Country"].dropna().unique()))
    rating = st.slider("Min Rating", 0.0, 5.0, 3.5)

# ---------------- FILTERING ----------------
filtered = df.copy()

if art_type != "All":
    filtered = filtered[filtered["Art_Type"] == art_type]

if country != "All":
    filtered = filtered[filtered["Country"] == country]

filtered = filtered[filtered["Rating"] >= rating]

# ---------------- EMPTY CHECK (IMPORTANT FIX) ----------------
if filtered.empty:
    st.warning("⚠️ No data found for selected filters. Try adjusting filters.")
    st.stop()

# ---------------- HOME PAGE ----------------
if page == "Home":

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        <div class="glass">
            <h1>🎨 Artist Analytics Studio</h1>
            <p>Explore artists, trends, ratings and performance insights in a modern dashboard.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.image("assets/artist.png", use_container_width=True)

    st.markdown("### 📊 Live Stats")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Artists", len(filtered))
    c2.metric("Avg Rating", round(filtered["Rating"].mean(), 2))
    c3.metric("Experience", round(filtered["Experience_Years"].mean(), 1))
    c4.metric("Art Sold", int(filtered["Artworks_Sold"].sum()))

    st.markdown("---")
    st.dataframe(filtered, use_container_width=True)

# ---------------- CHARTS PAGE ----------------
if page == "Charts":

    st.title("📊 Visual Analytics")

    col1, col2 = st.columns(2)

    with col1:
        bar = filtered.groupby("Art_Type")["Artworks_Sold"].mean().reset_index()

        fig = px.bar(
            bar,
            x="Art_Type",
            y="Artworks_Sold",
            color="Art_Type",
            template="plotly_dark",
            title="Average Art Sold"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        pie = filtered["Country"].value_counts().reset_index()
        pie.columns = ["Country", "Count"]

        fig = px.pie(
            pie,
            names="Country",
            values="Count",
            hole=0.5,
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        fig = px.histogram(
            filtered,
            x="Rating",
            nbins=10,
            template="plotly_dark",
            title="Rating Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        fig = px.scatter(
            filtered,
            x="Experience_Years",
            y="Rating",
            size="Artworks_Sold",
            color="Art_Type",
            hover_name="Artist_Name",
            template="plotly_dark",
            title="Experience vs Rating"
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------------- INSIGHTS PAGE ----------------
if page == "Insights":

    st.title("💡 AI Style Insights")

    popular = filtered["Art_Type"].mode()[0] if not filtered["Art_Type"].mode().empty else "N/A"
    top_country = filtered["Country"].mode()[0] if not filtered["Country"].mode().empty else "N/A"

    top_artist_row = filtered.sort_values("Rating", ascending=False).head(1)

    if not top_artist_row.empty:
        top_artist = top_artist_row.iloc[0]["Artist_Name"]
    else:
        top_artist = "N/A"

    st.info(f"""
    🎨 Most Popular Art Type: **{popular}**

    🌍 Top Country: **{top_country}**

    🏆 Top Artist: **{top_artist}**

    ⭐ Avg Rating: **{filtered['Rating'].mean():.2f}**
    """)

    quotes = [
        "Art is not what you see, but what you make others see.",
        "Creativity takes courage.",
        "Every artist was first an amateur.",
        "Art is freedom made visible."
    ]

    st.success(random.choice(quotes))

# ---------------- EXPORT PAGE ----------------
if page == "Export":

    st.title("📥 Export Data")

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Artist Data",
        csv,
        "artists.csv",
        "text/csv"
    )

    st.dataframe(filtered)