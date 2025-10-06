import os
from typing import Optional

import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

st.set_page_config(page_title="CORD-19 Data Explorer", layout="wide")

DATA_PATH_DEFAULT = os.path.join("data", "metadata.csv")


@st.cache_data(show_spinner=True)
def load_data(path: str, nrows: Optional[int] = None) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False, nrows=nrows)
    # Basic cleaning similar to script
    if "publish_time" in df.columns:
        df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
        df["year"] = df["publish_time"].dt.year
    for col in ["title", "journal", "source_x", "authors"]:
        if col in df.columns:
            df[col] = df[col].astype(str).replace({"nan": np.nan}).str.strip()
    if "title" in df.columns:
        df["title_word_count"] = df["title"].fillna("").apply(lambda x: len(x.split()))
    return df


def wordcloud_from_titles(df: pd.DataFrame):
    titles = df.get("title")
    if titles is None:
        st.info("Title column not found.")
        return
    text = " ".join(t for t in titles.dropna().astype(str))
    text = text.replace("COVID-19", "covid").replace("SARS-CoV-2", "sarscov2")
    wc = WordCloud(width=1200, height=600, background_color="white", collocations=False).generate(text)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    st.pyplot(fig, use_container_width=True)


st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers. Place `metadata.csv` under `data/`.")

with st.sidebar:
    st.header("Settings")
    data_path = st.text_input("Path to metadata.csv", DATA_PATH_DEFAULT)
    nrows = st.number_input("Row limit (optional)", min_value=0, value=0, step=10000, help="0 = load all")
    nrows = None if nrows == 0 else int(nrows)

if not os.path.exists(data_path):
    st.warning(f"Could not find file at {data_path}. Download from Kaggle and place it under data/.")
    st.stop()

with st.spinner("Loading data..."):
    df = load_data(data_path, nrows=nrows)

# Sidebar filters derived from data
min_year = int(df["year"].min()) if df.get("year") is not None and df["year"].notna().any() else 2019
max_year = int(df["year"].max()) if df.get("year") is not None and df["year"].notna().any() else 2022

with st.sidebar:
    year_range = st.slider("Select year range", min_year, max_year, (min_year, max_year))
    top_n_journals = st.slider("Top N journals", 5, 30, 10)
    source_col = "source_x" if "source_x" in df.columns else None

# Apply filters
if "year" in df.columns:
    df_filtered = df[df["year"].between(year_range[0], year_range[1])]
else:
    df_filtered = df.copy()

# Layout: 2 columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("Publications by Year")
    if "year" in df_filtered.columns and df_filtered["year"].notna().any():
        year_counts = df_filtered["year"].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(6, 3))
        sns.barplot(x=year_counts.index.astype(int), y=year_counts.values, ax=ax, color="#4C78A8")
        ax.set_xlabel("Year")
        ax.set_ylabel("Count")
        st.pyplot(fig, use_container_width=True)
    else:
        st.info("No year information available.")

with col2:
    st.subheader("Top Journals")
    if "journal" in df_filtered.columns:
        counts = df_filtered["journal"].dropna().value_counts().head(top_n_journals).sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(x=counts.values, y=counts.index, ax=ax, color="#F58518")
        ax.set_xlabel("Count")
        ax.set_ylabel("Journal")
        st.pyplot(fig, use_container_width=True)
    else:
        st.info("No journal column present.")

st.subheader("Source Distribution")
if source_col is not None:
    counts = df_filtered[source_col].fillna("Unknown").value_counts().head(15)
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.barplot(x=counts.values, y=counts.index, ax=ax, color="#54A24B")
    ax.set_xlabel("Count")
    ax.set_ylabel("Source")
    st.pyplot(fig, use_container_width=True)
else:
    st.info("No source column present.")

st.subheader("Title Word Cloud")
wordcloud_from_titles(df_filtered)

st.subheader("Sample Data")
st.dataframe(df_filtered.head(200), use_container_width=True)
