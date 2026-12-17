# 🏅 120 Years of Olympic History — Data Analysis

## Project Question
> *How have athlete bodies and women's participation changed, and how has India performed?*

**Dataset:** [120 years of Olympic history (Kaggle)](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results)  
**Size:** 271,116 rows × 15 cols  |  **Period:** Athens 1896 → Rio 2016

---

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the analysis pipeline (once)
```bash
python section3_cleaning.py      # cleans data → athletes_clean.parquet
python section4_manipulation.py  # aggregations → *.parquet
python section9_insights.py      # insights → insights.json
```

### 3. Launch the Streamlit app
```bash
streamlit run app.py
```

---

## Project Structure

| File | Purpose |
|---|---|
| `section1_datatable.py`   | Data table inspection |
| `section2_profile.py`     | Column profiling & data dictionary |
| `section3_cleaning.py`    | Data cleaning → `athletes_clean.parquet` |
| `section4_manipulation.py`| Aggregations & derived tables |
| `section5_distribution.py`| Distribution charts (PNG) |
| `section6_statistics.py`  | Hypothesis tests, CI, regression |
| `section7_correlation.py` | Correlation heatmaps & scatter plots |
| `section9_insights.py`    | Insights & conclusion → `insights.json` |
| `app.py`                  | Streamlit app (10 pages) |
| `requirements.txt`        | Python dependencies |

---

## Streamlit App Pages

| Page | Description |
|---|---|
| 🗂 Data Table      | Searchable table, column guide, coverage |
| 📋 Profile         | Column profile, missing map, dtypes |
| 📈 Distribution    | Histogram + box + outliers for any column |
| 📐 Statistics      | Group means, CI, t-test, chi-square |
| 🔗 Correlation     | Heatmap, scatter picker, top pairs |
| 📊 Visualisation   | 8 story charts (women trend, India, BMI, etc.) |
| 💡 Insights        | 5 insights + conclusion + recommendations |
| 🌍 Country         | Per-country medals, athletes, trends |
| 🏅 Sport Explorer  | Physique by sport, country rankings |
| 🔍 Athlete Search  | Search any athlete by name |

---

## 5 Key Insights

1. **Women's participation: 0% → 45%** in 120 years (sharpest growth post-1976)
2. **USA/Russia/Germany own 55%** of all Olympic medals
3. **India: 88% of medals from Hockey** — 173 of 197 total
4. **Height is the top physical predictor** in Swimming (Cohen's d = 0.44, t-test p < 0.0001)
5. **Athletes are ageing**: mean age rose from 24.4 (1980) → 26.4 (2016) while getting leaner

---

## Licence
Data: [CC0 Public Domain](https://creativecommons.org/publicdomain/zero/1.0/) via Kaggle  
Analysis: MIT
