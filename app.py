"""
CORD-19 Data Explorer - Streamlit Application
Interactive dashboard for COVID-19 research papers
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re

# page config
st.set_page_config(page_title="CORD-19 Explorer", page_icon="🦠", layout="wide")

# custom CSS
st.markdown(
    """
    <style>
    .main-header {
        font-size: 3rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    </style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(sample_size=10000):
    """Load and cache the data"""
    try:
        df = pd.read_csv("metadata.csv", nrows=sample_size)

        # clean and prepare
        df = df.dropna(subset=["title"])
        df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
        df["year"] = df["publish_time"].dt.year
        df["abstract_word_count"] = (
            df["abstract"].fillna("").apply(lambda x: len(str(x).split()))
        )
        df["journal"] = df["journal"].fillna("Unknown")

        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None


def extract_common_words(df, column="title", top_n=20):
    """Extract most common words"""
    text = " ".join(df[column].dropna().astype(str))
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    words = text.split()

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
        "covid",
        "19",
        "coronavirus",
        "sars",
        "cov",
    }

    words = [w for w in words if w not in stopwords and len(w) > 2]
    return Counter(words).most_common(top_n)


def main():
    # header
    st.markdown(
        '<h1 class="main-header">🦠 CORD-19 Data Explorer</h1>', unsafe_allow_html=True
    )
    st.markdown(
        '<p class="sub-header">Interactive exploration of COVID-19 research papers</p>',
        unsafe_allow_html=True,
    )

    # sidebar
    st.sidebar.header("⚙️ Settings")

    sample_size = st.sidebar.slider(
        "Number of papers to analyze",
        min_value=1000,
        max_value=50000,
        value=10000,
        step=1000,
        help="Larger samples take longer to load",
    )

    # load data
    with st.spinner("Loading data..."):
        df = load_data(sample_size)

    if df is None:
        st.error(
            "Could not load data. Make sure metadata.csv is in the same directory."
        )
        return

    # overview metrics
    st.header("📊 Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Papers", f"{len(df):,}")

    with col2:
        if "year" in df.columns:
            year_range = f"{df['year'].min():.0f} - {df['year'].max():.0f}"
            st.metric("Year Range", year_range)

    with col3:
        if "journal" in df.columns:
            unique_journals = df["journal"].nunique()
            st.metric("Unique Journals", f"{unique_journals:,}")

    with col4:
        if "abstract_word_count" in df.columns:
            avg_words = df["abstract_word_count"].mean()
            st.metric("Avg Abstract Length", f"{avg_words:.0f} words")

    st.divider()

    # filters
    st.header("🔍 Filters")

    col1, col2 = st.columns(2)

    with col1:
        if "year" in df.columns:
            min_year = int(df["year"].min())
            max_year = int(df["year"].max())
            year_range = st.slider(
                "Select Year Range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year),
            )
            df_filtered = df[
                (df["year"] >= year_range[0]) & (df["year"] <= year_range[1])
            ]
        else:
            df_filtered = df

    with col2:
        if "journal" in df.columns:
            top_journals = df["journal"].value_counts().head(20).index.tolist()
            selected_journals = st.multiselect(
                "Filter by Journal (optional)",
                options=top_journals,
                default=None,
                help="Leave empty to include all journals",
            )

            if selected_journals:
                df_filtered = df_filtered[
                    df_filtered["journal"].isin(selected_journals)
                ]

    st.info(f"Showing {len(df_filtered):,} papers after filtering")

    st.divider()

    # visualizations
    st.header("📈 Visualizations")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📅 Timeline", "📚 Journals", "📝 Word Analysis", "📊 Statistics"]
    )

    with tab1:
        st.subheader("Publications Over Time")

        if "year" in df_filtered.columns:
            year_counts = df_filtered["year"].value_counts().sort_index()

            fig, ax = plt.subplots(figsize=(12, 6))
            ax.plot(
                year_counts.index,
                year_counts.values,
                marker="o",
                linewidth=2,
                color="#2E86AB",
            )
            ax.fill_between(
                year_counts.index, year_counts.values, alpha=0.3, color="#2E86AB"
            )
            ax.set_xlabel("Year", fontsize=12)
            ax.set_ylabel("Number of Papers", fontsize=12)
            ax.set_title(
                "Research Papers Published Over Time", fontsize=14, fontweight="bold"
            )
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)

            # show data table
            if st.checkbox("Show year data"):
                st.dataframe(year_counts.to_frame("Count"))

    with tab2:
        st.subheader("Top Publishing Journals")

        top_n = st.slider("Number of journals to display", 5, 20, 10)

        if "journal" in df_filtered.columns:
            journal_counts = df_filtered["journal"].value_counts().head(top_n)

            fig, ax = plt.subplots(figsize=(12, 8))
            colors = plt.cm.viridis(range(len(journal_counts)))
            ax.barh(range(len(journal_counts)), journal_counts.values, color=colors)
            ax.set_yticks(range(len(journal_counts)))
            ax.set_yticklabels(journal_counts.index)
            ax.set_xlabel("Number of Papers", fontsize=12)
            ax.set_title(f"Top {top_n} Journals", fontsize=14, fontweight="bold")
            ax.invert_yaxis()
            st.pyplot(fig)

            # show percentages
            total = len(df_filtered)
            journal_df = pd.DataFrame(
                {
                    "Journal": journal_counts.index,
                    "Papers": journal_counts.values,
                    "Percentage": (journal_counts.values / total * 100).round(2),
                }
            )
            st.dataframe(journal_df, use_container_width=True)

    with tab3:
        st.subheader("Common Words in Titles")

        top_words = st.slider("Number of words to display", 10, 30, 20)

        word_counts = extract_common_words(df_filtered, "title", top_words)

        if word_counts:
            words, counts = zip(*word_counts)

            fig, ax = plt.subplots(figsize=(12, 8))
            colors = plt.cm.plasma(range(len(words)))
            ax.bar(range(len(words)), counts, color=colors, edgecolor="black")
            ax.set_xticks(range(len(words)))
            ax.set_xticklabels(words, rotation=45, ha="right")
            ax.set_ylabel("Frequency", fontsize=12)
            ax.set_title(
                "Most Common Words in Paper Titles", fontsize=14, fontweight="bold"
            )
            st.pyplot(fig)

            # word frequency table
            word_df = pd.DataFrame({"Word": words, "Frequency": counts})
            st.dataframe(word_df, use_container_width=True)

    with tab4:
        st.subheader("Abstract Word Count Distribution")

        if "abstract_word_count" in df_filtered.columns:
            word_counts_filtered = df_filtered["abstract_word_count"][
                df_filtered["abstract_word_count"] > 0
            ]

            fig, ax = plt.subplots(figsize=(12, 6))
            ax.hist(
                word_counts_filtered,
                bins=50,
                color="#A23B72",
                edgecolor="black",
                alpha=0.7,
            )
            ax.axvline(
                word_counts_filtered.median(),
                color="red",
                linestyle="--",
                linewidth=2,
                label=f"Median: {word_counts_filtered.median():.0f} words",
            )
            ax.axvline(
                word_counts_filtered.mean(),
                color="orange",
                linestyle="--",
                linewidth=2,
                label=f"Mean: {word_counts_filtered.mean():.0f} words",
            )
            ax.set_xlabel("Word Count", fontsize=12)
            ax.set_ylabel("Frequency", fontsize=12)
            ax.set_title(
                "Distribution of Abstract Lengths", fontsize=14, fontweight="bold"
            )
            ax.legend()
            st.pyplot(fig)

            # statistics
            st.markdown("### Summary Statistics")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Mean", f"{word_counts_filtered.mean():.0f} words")
            with col2:
                st.metric("Median", f"{word_counts_filtered.median():.0f} words")
            with col3:
                st.metric("Std Dev", f"{word_counts_filtered.std():.0f}")

    st.divider()

    # data preview
    st.header("🔎 Data Preview")

    columns_to_show = st.multiselect(
        "Select columns to display",
        options=df_filtered.columns.tolist(),
        default=["title", "journal", "year", "abstract_word_count"][
            : min(4, len(df_filtered.columns))
        ],
    )

    if columns_to_show:
        st.dataframe(df_filtered[columns_to_show].head(100), use_container_width=True)

    # download option
    st.divider()
    st.header("💾 Download Data")

    csv = df_filtered.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="cord19_filtered.csv",
        mime="text/csv",
    )

    # footer
    st.divider()
    st.markdown(
        """
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>CORD-19 Data Explorer | Built with Streamlit</p>
        <p>Data source: <a href='https://www.kaggle.com/allen-institute-for-ai/CORD-19-research-challenge'>CORD-19 Dataset</a></p>
    </div>
    """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
