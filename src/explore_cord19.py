import argparse
import os
from typing import Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud


def load_metadata(path: str, nrows: Optional[int] = None) -> pd.DataFrame:
    """Load metadata.csv into a DataFrame.

    Parameters
    ----------
    path : str
        Path to metadata.csv
    nrows : Optional[int]
        Optional row limit for quicker experimentation
    """
    df = pd.read_csv(path, low_memory=False, nrows=nrows)
    return df


def basic_info(df: pd.DataFrame) -> None:
    print("\n=== Basic Info ===")
    print("Shape:", df.shape)
    print("\nDtypes:\n", df.dtypes)
    print("\nMissing values (top 20):\n", df.isna().sum().sort_values(ascending=False).head(20))
    print("\nDescribe (numeric):\n", df.describe(include=[np.number]))


def clean_and_engineer(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Standardize key text columns
    for col in ["title", "journal", "source_x", "authors"]:
        if col in df.columns:
            df[col] = df[col].astype(str).replace({"nan": np.nan}).str.strip()

    # Parse publish_time and extract year
    if "publish_time" in df.columns:
        df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
        df["year"] = df["publish_time"].dt.year

    # Simple feature: title word count
    if "title" in df.columns:
        df["title_word_count"] = df["title"].fillna("").apply(lambda x: len(x.split()))

    return df


def plot_publications_by_year(df: pd.DataFrame, out_dir: str) -> str:
    path = os.path.join(out_dir, "publications_by_year.png")
    year_counts = df["year"].dropna().value_counts().sort_index()
    plt.figure(figsize=(8, 4))
    sns.barplot(x=year_counts.index.astype(int), y=year_counts.values, color="#4C78A8")
    plt.title("Publications by Year")
    plt.xlabel("Year")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_top_journals(df: pd.DataFrame, out_dir: str, top_n: int = 10) -> str:
    path = os.path.join(out_dir, "top_journals.png")
    if "journal" not in df.columns:
        return path
    counts = df["journal"].dropna().value_counts().head(top_n).sort_values(ascending=True)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=counts.values, y=counts.index, color="#F58518")
    plt.title(f"Top {top_n} Journals")
    plt.xlabel("Count")
    plt.ylabel("Journal")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_source_distribution(df: pd.DataFrame, out_dir: str) -> str:
    path = os.path.join(out_dir, "source_distribution.png")
    col = "source_x" if "source_x" in df.columns else None
    if col is None:
        return path
    counts = df[col].fillna("Unknown").value_counts().head(15)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=counts.values, y=counts.index, color="#54A24B")
    plt.title("Paper Count by Source (Top 15)")
    plt.xlabel("Count")
    plt.ylabel("Source")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def plot_title_wordcloud(df: pd.DataFrame, out_dir: str) -> str:
    path = os.path.join(out_dir, "titles_wordcloud.png")
    titles = df.get("title")
    if titles is None:
        return path
    text = " ".join(t for t in titles.dropna().astype(str))
    # Very light normalization
    text = text.replace("COVID-19", "covid").replace("SARS-CoV-2", "sarscov2")
    wc = WordCloud(width=1200, height=600, background_color="white", collocations=False).generate(text)
    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def main():
    parser = argparse.ArgumentParser(description="Explore CORD-19 metadata and create basic plots.")
    parser.add_argument("--metadata_path", type=str, default="data/metadata.csv", help="Path to metadata.csv")
    parser.add_argument("--out_dir", type=str, default="outputs", help="Directory to save outputs")
    parser.add_argument("--nrows", type=int, default=None, help="Optional row limit for faster runs")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    if not os.path.exists(args.metadata_path):
        raise FileNotFoundError(f"metadata.csv not found at {args.metadata_path}. Place it under data/.")

    print("Loading data...")
    df = load_metadata(args.metadata_path, nrows=args.nrows)

    basic_info(df)

    print("\nCleaning and engineering features...")
    df_clean = clean_and_engineer(df)

    print("\nCreating plots...")
    p1 = plot_publications_by_year(df_clean, args.out_dir)
    print("Saved:", p1)
    p2 = plot_top_journals(df_clean, args.out_dir)
    print("Saved:", p2)
    p3 = plot_source_distribution(df_clean, args.out_dir)
    print("Saved:", p3)
    p4 = plot_title_wordcloud(df_clean, args.out_dir)
    print("Saved:", p4)

    # Optionally save a small sample for review
    sample_path = os.path.join(args.out_dir, "sample_clean.csv")
    df_clean.head(1000).to_csv(sample_path, index=False)
    print("Saved sample:", sample_path)


if __name__ == "__main__":
    main()
