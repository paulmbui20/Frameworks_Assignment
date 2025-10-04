"""
CORD-19 Data Analysis Script
Analyzing COVID-19 research papers metadata
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re

# Set style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)


def load_data(filepath, sample_size=None):
    """Load the CORD-19 metadata"""
    try:
        print("Loading data...")
        if sample_size:
            df = pd.read_csv(filepath, nrows=sample_size)
            print(f"Loaded {sample_size} sample rows")
        else:
            df = pd.read_csv(filepath)
            print("Loaded full dataset")

        print(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        return df

    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found")
        print("Please download metadata.csv from CORD-19 dataset")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None


def explore_data(df):
    """Basic data exploration"""
    print("\n" + "=" * 60)
    print("DATA EXPLORATION")
    print("=" * 60)

    print("\nFirst 5 rows:")
    print(df.head())

    print("\n" + "-" * 60)
    print("Dataset Information:")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn Names:")
    for col in df.columns:
        print(f"  - {col}")

    print("\n" + "-" * 60)
    print("Data Types:")
    print(df.dtypes)

    print("\n" + "-" * 60)
    print("Missing Values:")
    missing = df.isnull().sum()
    missing_percent = (missing / len(df)) * 100

    missing_df = pd.DataFrame({"Missing": missing, "Percent": missing_percent})
    print(missing_df[missing_df["Missing"] > 0].sort_values("Missing", ascending=False))


def clean_data(df):
    """Clean and prepare the data"""
    print("\n" + "=" * 60)
    print("DATA CLEANING")
    print("=" * 60)

    # make a copy
    df_clean = df.copy()

    # drop rows where title is missing
    if "title" in df_clean.columns:
        before = len(df_clean)
        df_clean = df_clean.dropna(subset=["title"])
        after = len(df_clean)
        print(f"Removed {before - after} rows with missing titles")

    # convert publish_time to datetime
    if "publish_time" in df_clean.columns:
        try:
            df_clean["publish_time"] = pd.to_datetime(
                df_clean["publish_time"], errors="coerce"
            )
            df_clean["year"] = df_clean["publish_time"].dt.year
            print("Created 'year' column from publish_time")
        except:
            print("Could not parse publish_time")

    # create abstract word count
    if "abstract" in df_clean.columns:
        df_clean["abstract_word_count"] = (
            df_clean["abstract"].fillna("").apply(lambda x: len(str(x).split()))
        )
        print("Created 'abstract_word_count' column")

    # fill missing journal names
    if "journal" in df_clean.columns:
        df_clean["journal"] = df_clean["journal"].fillna("Unknown")

    print(f"\nFinal dataset shape: {df_clean.shape}")

    return df_clean


def analyze_publications_by_year(df):
    """Analyze papers by publication year"""
    if "year" not in df.columns:
        print("Year column not available")
        return None

    # filter valid years (2000-2024)
    df_filtered = df[(df["year"] >= 2000) & (df["year"] <= 2024)]
    year_counts = df_filtered["year"].value_counts().sort_index()

    print("\nPublications by Year:")
    print(year_counts)

    return year_counts


def analyze_top_journals(df, top_n=10):
    """Find top journals"""
    if "journal" not in df.columns:
        print("Journal column not available")
        return None

    journal_counts = df["journal"].value_counts().head(top_n)

    print(f"\nTop {top_n} Journals:")
    print(journal_counts)

    return journal_counts


def extract_common_words(df, column="title", top_n=20):
    """Extract most common words from titles"""
    if column not in df.columns:
        print(f"{column} column not available")
        return None

    # combine all text
    text = " ".join(df[column].dropna().astype(str))

    # clean and tokenize
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    words = text.split()

    # remove common stopwords
    stopwords = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "but",
        "in",
        "on",
        "at",
        "to",
        "for",
        "of",
        "with",
        "by",
        "from",
        "as",
        "is",
        "was",
        "are",
        "were",
        "been",
        "be",
        "have",
        "has",
        "had",
        "do",
        "does",
        "did",
        "will",
        "would",
        "could",
        "should",
        "may",
        "might",
        "can",
        "this",
        "that",
        "these",
        "those",
        "it",
        "its",
    }

    words = [w for w in words if w not in stopwords and len(w) > 2]

    # count words
    word_counts = Counter(words).most_common(top_n)

    print(f"\nTop {top_n} words in {column}:")
    for word, count in word_counts:
        print(f"  {word}: {count}")

    return word_counts


def create_visualizations(df, year_counts, journal_counts, word_counts):
    """Create all visualizations"""
    print("\n" + "=" * 60)
    print("CREATING VISUALIZATIONS")
    print("=" * 60)

    plt.figure(figsize=(16, 10))

    # 1. Publications over time
    plt.subplot(2, 2, 1)
    if year_counts is not None:
        plt.plot(
            year_counts.index,
            year_counts.values,
            marker="o",
            linewidth=2,
            color="#2E86AB",
        )
        plt.fill_between(
            year_counts.index, year_counts.values, alpha=0.3, color="#2E86AB"
        )
        plt.title("Publications Over Time", fontsize=14, fontweight="bold")
        plt.xlabel("Year")
        plt.ylabel("Number of Papers")
        plt.grid(True, alpha=0.3)

    # 2. Top journals
    plt.subplot(2, 2, 2)
    if journal_counts is not None:
        colors = plt.cm.viridis(range(len(journal_counts)))
        plt.barh(range(len(journal_counts)), journal_counts.values, color=colors)
        plt.yticks(range(len(journal_counts)), journal_counts.index)
        plt.title("Top 10 Journals", fontsize=14, fontweight="bold")
        plt.xlabel("Number of Papers")
        plt.gca().invert_yaxis()

    # 3. Abstract word count distribution
    plt.subplot(2, 2, 3)
    if "abstract_word_count" in df.columns:
        word_counts_filtered = df["abstract_word_count"][df["abstract_word_count"] > 0]
        plt.hist(
            word_counts_filtered, bins=50, color="#A23B72", edgecolor="black", alpha=0.7
        )
        plt.title(
            "Distribution of Abstract Word Counts", fontsize=14, fontweight="bold"
        )
        plt.xlabel("Word Count")
        plt.ylabel("Frequency")
        plt.axvline(
            word_counts_filtered.median(),
            color="red",
            linestyle="--",
            label=f"Median: {word_counts_filtered.median():.0f}",
        )
        plt.legend()

    # 4. Top words
    plt.subplot(2, 2, 4)
    if word_counts:
        words, counts = zip(*word_counts[:15])
        colors = plt.cm.plasma(range(len(words)))
        plt.bar(range(len(words)), counts, color=colors, edgecolor="black")
        plt.xticks(range(len(words)), words, rotation=45, ha="right")
        plt.title("Most Common Words in Titles", fontsize=14, fontweight="bold")
        plt.ylabel("Frequency")

    plt.tight_layout()

    try:
        plt.savefig("cord19_analysis.png", dpi=300, bbox_inches="tight")
        print("✓ Visualizations saved as 'cord19_analysis.png'")
    except Exception as e:
        print(f"Could not save plot: {e}")

    plt.show()


def main():
    """Main analysis pipeline"""
    print("=" * 60)
    print("CORD-19 DATA ANALYSIS")
    print("=" * 60)

    # load data (use sample for faster testing)
    filepath = "metadata.csv"
    df = load_data(filepath, sample_size=10000)  # Remove sample_size for full data

    if df is None:
        return

    # explore
    explore_data(df)

    # clean
    df_clean = clean_data(df)

    # analyze
    print("\n" + "=" * 60)
    print("DATA ANALYSIS")
    print("=" * 60)

    year_counts = analyze_publications_by_year(df_clean)
    journal_counts = analyze_top_journals(df_clean)
    word_counts = extract_common_words(df_clean)

    # visualize
    create_visualizations(df_clean, year_counts, journal_counts, word_counts)

    # summary statistics
    print("\n" + "=" * 60)
    print("SUMMARY STATISTICS")
    print("=" * 60)
    print(f"Total papers analyzed: {len(df_clean)}")
    if "year" in df_clean.columns:
        print(
            f"Year range: {df_clean['year'].min():.0f} - {df_clean['year'].max():.0f}"
        )
    if "abstract_word_count" in df_clean.columns:
        print(
            f"Average abstract length: {df_clean['abstract_word_count'].mean():.0f} words"
        )
    print("\n✓ Analysis complete!")


if __name__ == "__main__":
    main()
