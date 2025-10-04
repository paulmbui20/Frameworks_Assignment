# CORD-19 Data Explorer 🦠

Interactive data analysis and visualization dashboard for COVID-19 research papers using Streamlit.

## 📌 Project Information

**Repository**: [Frameworks_Assignment](https://github.com/paulmbui20/Frameworks_Assignment.git)  
**Author**: Paul Mbui  
**Course**: PLP - Python Programming  
**Framework**: Streamlit

## 🎯 Overview

This project analyzes the CORD-19 dataset containing COVID-19 research papers metadata. It provides:
- Data loading and cleaning pipeline
- Statistical analysis of publications
- Interactive visualizations
- Streamlit web application for exploration

## ✨ Features

✅ **Data Processing** - Load and clean large CSV files  
✅ **Statistical Analysis** - Publications trends, top journals, word frequency  
✅ **Interactive Dashboard** - Streamlit app with filters and controls  
✅ **Multiple Visualizations** - Timeline, bar charts, histograms, word analysis  
✅ **Data Export** - Download filtered results  

## 🚀 Quick Start

### Prerequisites

```bash
Python 3.7+
pandas
matplotlib
seaborn
streamlit
```

### Installation

1. **Clone repository**
```bash
git clone https://github.com/paulmbui20/Frameworks_Assignment.git
cd Frameworks_Assignment
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Download dataset**
- Visit [CORD-19 on Kaggle](https://www.kaggle.com/allen-institute-for-ai/CORD-19-research-challenge)
- Download `metadata.csv`
- Place in project directory

4. **Run analysis script**
```bash
python data_analysis.py
```

5. **Launch Streamlit app**
```bash
streamlit run app.py
```

## 📂 Project Structure

```
Frameworks_Assignment/
│
├── data_analysis.py          # Analysis script
├── app.py                    # Streamlit application
├── README.md                 # Documentation
├── requirements.txt          # Dependencies
├── metadata.csv             # Dataset (not included)
└── cord19_analysis.png      # Generated plots
```

## 📖 Usage

### Analysis Script

```bash
python data_analysis.py
```

Performs:
- Data loading and exploration
- Cleaning and preprocessing
- Statistical analysis
- Visualization generation

### Streamlit App

```bash
streamlit run app.py
```

Features:
- **Filters**: Year range, journal selection
- **Tabs**: Timeline, Journals, Words, Statistics
- **Interactive**: Sliders, dropdowns, checkboxes
- **Export**: Download filtered data

## 🔍 Analysis Components

### Part 1: Data Loading

```python
df = pd.read_csv('metadata.csv', nrows=10000)
print(df.shape)
print(df.info())
```

### Part 2: Data Cleaning

```python
df = df.dropna(subset=['title'])
df['year'] = pd.to_datetime(df['publish_time']).dt.year
df['abstract_word_count'] = df['abstract'].apply(lambda x: len(str(x).split()))
```

### Part 3: Analysis

- Publications by year
- Top journals
- Common words in titles
- Abstract length distribution

### Part 4: Visualization

- Line chart: Publications over time
- Bar chart: Top journals
- Histogram: Abstract word counts
- Bar chart: Common words

## 📊 Key Findings

### Publication Trends
- Spike in COVID-19 research during 2020-2021
- Continued growth in pandemic-related publications
- Multiple journals dedicated to rapid publishing

### Top Journals
- bioRxiv and medRxiv lead preprint publications
- Traditional journals: PLOS ONE, Nature, Science
- Specialized journals focus on virology and epidemiology

### Content Analysis
- Common topics: viral, infection, patient, treatment
- Average abstract: ~200 words
- Technical medical terminology prevalent

## 🛠️ Technical Details

### Data Processing Pipeline

1. **Load** → Read CSV with pandas
2. **Explore** → Check shape, types, missing values
3. **Clean** → Handle nulls, convert dates, create features
4. **Analyze** → Compute statistics and patterns
5. **Visualize** → Create charts and graphs

### Streamlit Components

```python
# Sidebar controls
sample_size = st.sidebar.slider("Papers to analyze", 1000, 50000, 10000)

# Metrics
st.metric("Total Papers", f"{len(df):,}")

# Visualizations
fig, ax = plt.subplots()
ax.plot(year_counts.index, year_counts.values)
st.pyplot(fig)

# Data tables
st.dataframe(df.head(100))
```

### Performance Optimization

- `@st.cache_data` for data loading
- Sample size control
- Efficient filtering
- Lazy loading for large datasets

## 🎓 Learning Outcomes

### Skills Developed

**Data Analysis:**
- Loading large datasets
- Handling missing values
- Feature engineering
- Statistical computation

**Visualization:**
- matplotlib plotting
- seaborn styling
- Chart customization
- Interactive dashboards

**Web Development:**
- Streamlit framework
- UI/UX design
- State management
- Responsive layouts

**Code Organization:**
- Modular functions
- Documentation
- Error handling
- Best practices

## 🐛 Troubleshooting

### Dataset Not Found
**Error**: `File 'metadata.csv' not found`  
**Solution**: Download from Kaggle and place in project directory

### Memory Issues
**Error**: `MemoryError` when loading data  
**Solution**: Reduce `sample_size` parameter or use `nrows` in `pd.read_csv()`

### Streamlit Port Conflict
**Error**: Port already in use  
**Solution**: `streamlit run app.py --server.port 8502`

### Missing Dependencies
**Error**: `ModuleNotFoundError`  
**Solution**: `pip install -r requirements.txt`

## 📋 Requirements