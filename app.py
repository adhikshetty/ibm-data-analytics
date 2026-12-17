"""
Olympic Games Data Analysis — Streamlit App
============================================
Run with:  streamlit run app.py
Pages: Data Table · Profile · Distribution · Statistics · Correlation ·
       Visualisation · Insights · Country · Sport Explorer · Athlete Search
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats as scipy_stats
import os, json, warnings
warnings.filterwarnings("ignore")

# ── Paths ────────────────────────────────────────────────────────────────────
DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    df = pd.read_parquet(os.path.join(DIR, "athletes_clean.parquet"))
    df["Age_band"] = df["Age_band"].astype(str)
    return df

@st.cache_data
def load_agg():
    medals_cy  = pd.read_parquet(os.path.join(DIR, "medals_country_year.parquet"))
    leaderboard= pd.read_parquet(os.path.join(DIR, "medals_leaderboard.parquet"))
    women      = pd.read_parquet(os.path.join(DIR, "women_share_year.parquet"))
    bmi_sport  = pd.read_parquet(os.path.join(DIR, "bmi_sport.parquet"))
    phys_trend = pd.read_parquet(os.path.join(DIR, "physical_trend.parquet"))
    india      = pd.read_parquet(os.path.join(DIR, "india_medals.parquet"))
    cs         = pd.read_parquet(os.path.join(DIR, "centre_spread.parquet"))
    return medals_cy, leaderboard, women, bmi_sport, phys_trend, india, cs

@st.cache_data
def load_insights():
    with open(os.path.join(DIR, "insights.json"), encoding="utf-8") as f:
        return json.load(f)

df = load_data()
medals_cy, leaderboard, women, bmi_sport, phys_trend, india, centre_spread = load_agg()
insights_data = load_insights()

MEDALS_COLORS = {"Gold":"#f59e0b","Silver":"#9ca3af","Bronze":"#b45309"}
PAGES = [
    "🗂 Data Table",
    "📋 Profile",
    "📈 Distribution",
    "📐 Statistics",
    "🔗 Correlation",
    "📊 Visualisation",
    "💡 Insights",
    "🌍 Country",
    "🏅 Sport Explorer",
    "🔍 Athlete Search",
]

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("🏅 Olympic Explorer")
page = st.sidebar.radio("Navigate", PAGES)

st.sidebar.markdown("---")
st.sidebar.subheader("Global Filters")
all_seasons = ["All","Summer","Winter"]
sel_season = st.sidebar.selectbox("Season", all_seasons)
year_min, year_max = int(df["Year"].min()), int(df["Year"].max())
sel_years = st.sidebar.slider("Year range", year_min, year_max, (year_min, year_max))
sel_sex  = st.sidebar.multiselect("Sex", ["M","F"], default=["M","F"])

def filter_df(d):
    out = d.copy()
    if sel_season != "All":
        out = out[out["Season"]==sel_season]
    out = out[(out["Year"]>=sel_years[0]) & (out["Year"]<=sel_years[1])]
    out = out[out["Sex"].isin(sel_sex)]
    return out

dff = filter_df(df)

# ── KPI Row ──────────────────────────────────────────────────────────────────
def kpi_row(d):
    cols = st.columns(5)
    cols[0].metric("Athletes",  f"{d['ID'].nunique():,}")
    cols[1].metric("Countries", f"{d['NOC'].nunique():,}")
    cols[2].metric("Sports",    f"{d['Sport'].nunique():,}")
    cols[3].metric("Events",    f"{d['Event'].nunique():,}")
    cols[4].metric("Medals",    f"{d['Medal_won'].sum():,}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — Data Table
# ══════════════════════════════════════════════════════════════════════════════
if page == "🗂 Data Table":
    st.title("🗂 Data Table")
    st.markdown("""
    > **One row** in this table is **one athlete's participation in one specific event at one specific Olympic Games.**
    """)
    kpi_row(dff)
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["Head (20)", "Tail (20)", "Random Sample (20)"])
    with tab1: st.dataframe(dff.head(20), use_container_width=True)
    with tab2: st.dataframe(dff.tail(20), use_container_width=True)
    with tab3: st.dataframe(dff.sample(min(20,len(dff)), random_state=42), use_container_width=True)

    st.markdown("---")
    st.subheader("Column Guide")
    col_guide = {
        "ID":"Unique integer identifying each athlete","Name":"Full athlete name",
        "Sex":"M or F","Age":"Age at time of Games (years, NaN if unknown)",
        "Height":"Height in cm (NaN if unknown)","Weight":"Weight in kg (NaN if unknown)",
        "Team":"Country/team label","NOC":"3-letter Olympic committee code",
        "Games":"Year + Season string","Year":"4-digit year",
        "Season":"Summer or Winter","City":"Host city","Sport":"Sport category",
        "Event":"Specific event","Medal":"Gold/Silver/Bronze or No Medal",
        "region":"Country name from NOC lookup","BMI":"Weight/Height² (derived)",
        "Age_band":"Age group (derived)","Medal_won":"1 if medal, 0 if not (derived)",
    }
    st.table(pd.DataFrame(list(col_guide.items()), columns=["Column","Meaning"]))

    st.subheader("Coverage")
    c1, c2 = st.columns(2)
    games_list = df[["Year","Season","City"]].drop_duplicates().sort_values("Year")
    c1.markdown(f"**Years:** {df['Year'].min()} – {df['Year'].max()}")
    c1.markdown(f"**Games:** {df['Games'].nunique()}")
    c1.markdown(f"**Cities:** {df['City'].nunique()}")
    c2.dataframe(games_list.tail(15), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — Profile
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Profile":
    st.title("📋 Profile & Data Description")
    kpi_row(dff)
    st.markdown("---")

    # Profile table
    st.subheader("Column Profile")
    col_types = {
        "ID":"ID/key","Name":"free text","Sex":"categorical binary",
        "Age":"numeric continuous","Height":"numeric continuous","Weight":"numeric continuous",
        "Team":"categorical nominal","NOC":"categorical code","Games":"composite string",
        "Year":"numeric discrete","Season":"categorical binary","City":"categorical nominal",
        "Sport":"categorical nominal","Event":"categorical nominal",
        "Medal":"categorical ordinal","region":"categorical nominal",
        "BMI":"numeric continuous","Age_band":"ordinal band",
        "Medal_won":"binary flag","Medal_clean":"categorical nominal",
    }
    rows = []
    for col in dff.columns:
        try:
            miss = dff[col].isna().mean()*100
            uniq = dff[col].nunique(dropna=True)
            ex   = str(dff[col].dropna().iloc[0])[:30] if dff[col].notna().any() else "—"
            rows.append({"Column":col,"dtype":str(dff[col].dtype),
                         "Missing%":f"{miss:.1f}%","Unique":uniq,"Example":ex,
                         "Type":col_types.get(col,"?")})
        except: pass
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    st.markdown("---")
    st.subheader("Missing Values")
    miss_data = {c: dff[c].isna().mean()*100 for c in dff.columns if dff[c].isna().any()}
    miss_df = pd.DataFrame(list(miss_data.items()), columns=["Column","Missing %"]).sort_values("Missing %", ascending=False)
    fig = px.bar(miss_df, x="Column", y="Missing %", title="Missing % per Column",
                 color="Missing %", color_continuous_scale="Reds")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Numeric Summary (describe)")
    st.dataframe(dff[["Age","Height","Weight","BMI","Year"]].describe().T.round(2), use_container_width=True)

    st.subheader("Categorical Summary (describe)")
    st.dataframe(dff.select_dtypes("object").describe().T, use_container_width=True)

    st.markdown("---")
    st.subheader("Duplicate Check")
    exact = dff.duplicated().sum()
    id_ev = dff.duplicated(subset=["ID","Event","Year"]).sum()
    c1, c2 = st.columns(2)
    c1.metric("Exact duplicate rows", f"{exact:,}")
    c2.metric("Dups on (ID,Event,Year)", f"{id_ev:,}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — Distribution
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Distribution":
    st.title("📈 Distribution")
    kpi_row(dff)
    st.markdown("---")

    num_col = st.selectbox("Select numeric column", ["Age","Height","Weight","BMI"])
    s = dff[num_col].dropna()

    # Centre & spread
    st.subheader("Centre & Spread")
    sk = scipy_stats.skew(s)
    ku = scipy_stats.kurtosis(s)
    sk_label = "symmetric" if abs(sk)<0.5 else ("right-skewed" if sk>0 else "left-skewed")
    cs_cols = st.columns(7)
    cs_cols[0].metric("Mean",   f"{s.mean():.1f}")
    cs_cols[1].metric("Median", f"{s.median():.1f}")
    cs_cols[2].metric("Std",    f"{s.std():.1f}")
    cs_cols[3].metric("IQR",    f"{s.quantile(.75)-s.quantile(.25):.1f}")
    cs_cols[4].metric("Min",    f"{s.min():.0f}")
    cs_cols[5].metric("Max",    f"{s.max():.0f}")
    cs_cols[6].metric("Skew",   f"{sk:.3f} ({sk_label})")

    # Histogram + box
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Histogram","Box Plot"])
    fig.add_trace(go.Histogram(x=s, nbinsx=50, name=num_col,
                               marker_color="#3b82d4", opacity=0.8), row=1, col=1)
    fig.add_vline(x=s.mean(), line_dash="dash", line_color="#1e3a5f",
                  annotation_text=f"Mean {s.mean():.1f}", row=1, col=1)
    fig.add_vline(x=s.median(), line_dash="dot", line_color="#ef4444",
                  annotation_text=f"Median {s.median():.1f}", row=1, col=1)
    fig.add_trace(go.Box(x=s, name=num_col, marker_color="#3b82d4",
                         boxmean=True), row=1, col=2)
    fig.update_layout(title=f"{num_col} Distribution", showlegend=False, height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Compare medallist vs non
    st.subheader(f"{num_col}: Medallists vs Non-Medallists")
    fig2 = go.Figure()
    fig2.add_trace(go.Histogram(x=dff[dff["Medal_won"]==0][num_col].dropna(),
                                name="No Medal", opacity=0.6,
                                histnorm="probability density",
                                marker_color="#3b82d4"))
    fig2.add_trace(go.Histogram(x=dff[dff["Medal_won"]==1][num_col].dropna(),
                                name="Medallist", opacity=0.7,
                                histnorm="probability density",
                                marker_color="#f97316"))
    fig2.update_layout(barmode="overlay", title=f"{num_col}: Medallists vs Non-Medallists",
                       height=380)
    st.plotly_chart(fig2, use_container_width=True)

    # Outliers
    st.subheader("Outliers (IQR Rule)")
    q1,q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3-q1
    outliers = dff[(dff[num_col]<q1-1.5*iqr)|(dff[num_col]>q3+1.5*iqr)][
        ["Name","Sex","Age","Height","Weight","Sport","Year",num_col]]
    st.write(f"Found {len(outliers):,} IQR outliers")
    st.dataframe(outliers.head(20), use_container_width=True)

    # Categorical distributions
    st.markdown("---")
    st.subheader("Categorical Distributions")
    cat_col = st.selectbox("Select categorical column",
                           ["Sex","Season","Medal_clean","Age_band","Sport"])
    vc = dff[cat_col].value_counts().reset_index()
    vc.columns = [cat_col, "Count"]
    vc["Pct"] = (vc["Count"]/vc["Count"].sum()*100).round(1)
    if len(vc) > 15:
        top15 = vc.head(15).copy()
        other_n = vc.iloc[15:]["Count"].sum()
        top15 = pd.concat([top15, pd.DataFrame([{cat_col:"Other","Count":other_n,"Pct":round(other_n/vc["Count"].sum()*100,1)}])])
        vc = top15
    fig3 = px.bar(vc, x=cat_col, y="Count", text="Pct",
                  title=f"{cat_col} Distribution", color="Count",
                  color_continuous_scale="Blues")
    fig3.update_traces(texttemplate="%{text}%", textposition="outside")
    st.plotly_chart(fig3, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — Statistics
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📐 Statistics":
    st.title("📐 Statistics")
    kpi_row(dff)
    st.markdown("---")

    # Group summary
    st.subheader("Group Summary by Sex")
    grp = dff.groupby("Sex")[["Age","Height","Weight","BMI"]].agg(
        ["mean","median","std","count"]).round(2)
    st.dataframe(grp, use_container_width=True)

    st.markdown("---")
    st.subheader("95% Confidence Interval — Mean Age")
    s_age = dff["Age"].dropna()
    if len(s_age) > 1:
        mean_a = s_age.mean()
        se_a   = scipy_stats.sem(s_age)
        ci     = scipy_stats.t.interval(0.95, df=len(s_age)-1, loc=mean_a, scale=se_a)
        c1,c2,c3 = st.columns(3)
        c1.metric("Mean Age", f"{mean_a:.2f}")
        c2.metric("95% CI Lower", f"{ci[0]:.3f}")
        c3.metric("95% CI Upper", f"{ci[1]:.3f}")

    st.markdown("---")
    st.subheader("t-Test: Medallist vs Non-Medallist Height by Sport")
    sport_sel = st.selectbox("Sport", sorted(dff["Sport"].unique()), index=0)
    sub_sport = dff[(dff["Sport"]==sport_sel) & dff["Height"].notna()]
    m_h  = sub_sport[sub_sport["Medal_won"]==1]["Height"]
    nm_h = sub_sport[sub_sport["Medal_won"]==0]["Height"]
    if len(m_h) > 10 and len(nm_h) > 10:
        t, p = scipy_stats.ttest_ind(m_h, nm_h, equal_var=False)
        d_eff = (m_h.mean()-nm_h.mean()) / np.sqrt((m_h.std()**2+nm_h.std()**2)/2)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Medallist Height", f"{m_h.mean():.1f} cm")
        c2.metric("Non-medal Height", f"{nm_h.mean():.1f} cm")
        c3.metric("t / p-value", f"{t:.2f} / {p:.4f}")
        c4.metric("Cohen's d", f"{d_eff:.3f}")
        verdict = "Significant difference" if p < 0.05 else "No significant difference"
        st.info(f"**{verdict}** (p {'<' if p<0.05 else '>='} 0.05)")
    else:
        st.warning("Not enough medal rows for this sport.")

    st.markdown("---")
    st.subheader("Chi-Square: Sex vs Medal")
    ct = pd.crosstab(dff["Sex"], dff["Medal_won"])
    chi2, p_chi, dof, _ = scipy_stats.chi2_contingency(ct)
    n_tot = ct.values.sum()
    cv = np.sqrt(chi2/(n_tot*(min(ct.shape)-1)))
    c1,c2,c3 = st.columns(3)
    c1.metric("chi²", f"{chi2:.1f}")
    c2.metric("p-value", f"{p_chi:.2e}")
    c3.metric("Cramer's V", f"{cv:.4f} (weak)")
    st.dataframe(pd.crosstab(dff["Sex"], dff["Medal_won"], normalize="index").round(3)*100,
                 use_container_width=True)

    st.markdown("---")
    st.subheader("Centre & Spread Table (all numeric columns)")
    st.dataframe(centre_spread, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — Correlation
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔗 Correlation":
    st.title("🔗 Correlation")
    kpi_row(dff)
    st.markdown("---")

    num_cols = ["Age","Height","Weight","BMI","Year","Medal_won"]
    sub = dff[num_cols].dropna()
    method = st.radio("Correlation method", ["pearson","spearman"], horizontal=True)
    corr = sub.corr(method=method).round(3)

    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1,
                    title=f"{method.capitalize()} Correlation Heatmap", aspect="auto")
    st.plotly_chart(fig, use_container_width=True)

    # Top pairs
    st.subheader("Top 10 Pairs by |r|")
    pairs = []
    cols = corr.columns.tolist()
    for i in range(len(cols)):
        for j in range(i+1, len(cols)):
            r = corr.iloc[i,j]
            pairs.append({"Col1":cols[i],"Col2":cols[j],"r":r,"|r|":abs(r)})
    pairs_df = pd.DataFrame(pairs).sort_values("|r|", ascending=False)
    st.dataframe(pairs_df.head(10).round(3), use_container_width=True)

    # Scatter picker
    st.markdown("---")
    st.subheader("Scatter Plot")
    c1,c2,c3 = st.columns(3)
    x_col = c1.selectbox("X axis", num_cols, index=1)
    y_col = c2.selectbox("Y axis", num_cols, index=2)
    color_col = c3.selectbox("Colour by", ["Sex","Season","Medal_clean"], index=0)
    sample_sc = dff[[x_col,y_col,color_col]].dropna().sample(min(3000,len(dff)), random_state=42)
    fig_sc = px.scatter(sample_sc, x=x_col, y=y_col, color=color_col,
                        opacity=0.4, trendline="ols",
                        title=f"{x_col} vs {y_col} (sample n=3,000)")
    st.plotly_chart(fig_sc, use_container_width=True)

    # Height vs Weight per sport
    st.markdown("---")
    st.subheader("Height vs Weight by Sport")
    sports_sel = st.multiselect("Sports", sorted(dff["Sport"].unique()),
                                default=["Athletics","Swimming","Gymnastics","Weightlifting"])
    sub_sp = dff[dff["Sport"].isin(sports_sel) & dff["Height"].notna() & dff["Weight"].notna()]
    fig_hw = px.scatter(sub_sp, x="Height", y="Weight", color="Sport",
                        opacity=0.4, facet_col="Sex", trendline="ols",
                        title="Height vs Weight by Sport & Sex")
    st.plotly_chart(fig_hw, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — Visualisation
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Visualisation":
    st.title("📊 Visualisation — Story Charts")

    # Chart 1: Women's participation line
    st.subheader("Women's Participation Over Time (Summer Games)")
    summer_w = women[women["Season"]=="Summer"].copy()
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=summer_w["Year"], y=summer_w["Women_pct"],
                              mode="lines+markers", name="Women %",
                              line=dict(color="#f97316", width=3),
                              marker=dict(size=6),
                              hovertemplate="Year: %{x}<br>Women: %{y}%"))
    fig1.add_hline(y=50, line_dash="dash", line_color="grey",
                   annotation_text="50% parity")
    fig1.update_layout(title="Women's Share of Summer Olympic Athletes (1896–2016)",
                       xaxis_title="Year", yaxis_title="% Female Athletes",
                       height=380)
    st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Physical trend
    st.subheader("Average Age, Height & Weight Trend (Summer Games)")
    summer_phys = phys_trend[phys_trend["Season"]=="Summer"]
    fig2 = make_subplots(rows=1, cols=3,
                         subplot_titles=["Mean Age","Mean Height (cm)","Mean Weight (kg)"])
    for col, row, c in [("Mean_Age",1,1),("Mean_Height",1,2),("Mean_Weight",1,3)]:
        fig2.add_trace(go.Scatter(x=summer_phys["Year"], y=summer_phys[col],
                                  mode="lines+markers",
                                  line=dict(color="#3b82d4", width=2)), row=row, col=c)
    fig2.update_layout(height=360, showlegend=False,
                       title="Physical Attributes of Summer Athletes Over Time")
    st.plotly_chart(fig2, use_container_width=True)

    # Chart 3: Medal leaderboard bar
    st.subheader("Top 20 Countries — All-Time Medal Count")
    top20 = leaderboard.head(20)
    fig3 = go.Figure()
    for medal, color in [("Bronze","#b45309"),("Silver","#9ca3af"),("Gold","#f59e0b")]:
        fig3.add_trace(go.Bar(name=medal, x=top20["region"], y=top20[medal],
                              marker_color=color))
    fig3.update_layout(barmode="stack", title="Top 20 Countries — All-Time Medals",
                       xaxis_tickangle=-40, height=440)
    st.plotly_chart(fig3, use_container_width=True)

    # Chart 4: India medals bar
    st.subheader("India — Medals by Sport")
    india_sport = (india.groupby(["Sport","Medal_clean"])
                   .size().reset_index(name="Count"))
    fig4 = px.bar(india_sport, x="Sport", y="Count", color="Medal_clean",
                  color_discrete_map=MEDALS_COLORS, barmode="stack",
                  title="India's Olympic Medals by Sport",
                  category_orders={"Medal_clean":["Gold","Silver","Bronze"]})
    fig4.update_layout(xaxis_tickangle=-40, height=420)
    st.plotly_chart(fig4, use_container_width=True)

    # Chart 5: India medals per Games (line)
    st.subheader("India — Medal Trend by Games")
    india_yr = india.groupby("Year")["Medal_won"].sum().reset_index(name="Medals")
    fig5 = px.line(india_yr, x="Year", y="Medals", markers=True,
                   title="India's Total Medals per Games",
                   color_discrete_sequence=["#22c55e"])
    fig5.update_layout(height=350)
    st.plotly_chart(fig5, use_container_width=True)

    # Chart 6: BMI per sport (interactive)
    st.subheader("BMI by Sport (sorted)")
    fig6 = px.bar(bmi_sport.sort_values("Median_BMI", ascending=False).head(30),
                  x="Sport", y="Median_BMI", color="Median_BMI",
                  color_continuous_scale="RdYlGn_r",
                  title="Median BMI by Sport (Top 30)")
    fig6.update_layout(xaxis_tickangle=-50, height=440)
    st.plotly_chart(fig6, use_container_width=True)

    # Chart 7: Medals over time for selected country (faceted)
    st.subheader("Medal Trend by Country & Season (Small Multiples)")
    _country_opts = sorted(leaderboard["region"].head(20).tolist())
    _defaults = [c for c in ["USA","Russia","China","UK"] if c in _country_opts]
    sel_countries = st.multiselect("Countries", _country_opts, default=_defaults)
    sel_seas_viz = st.radio("Season", ["Summer","Winter","Both"], horizontal=True)
    sub_trend = medals_cy[medals_cy["region"].isin(sel_countries)]
    if sel_seas_viz != "Both":
        sub_trend = sub_trend[sub_trend["Season"]==sel_seas_viz]
    fig7 = px.line(sub_trend, x="Year", y="Total", color="region",
                   facet_col="Season" if sel_seas_viz=="Both" else None,
                   markers=True, title="Medal Trend by Country",
                   labels={"Total":"Total Medals"})
    fig7.update_layout(height=420)
    st.plotly_chart(fig7, use_container_width=True)

    # Chart 8: Height vs Weight scatter (interactive, faceted by Sex)
    st.subheader("Height vs Weight — Interactive Scatter")
    sports_sc = st.multiselect("Filter sports",
                               sorted(dff["Sport"].unique()),
                               default=["Athletics","Swimming","Gymnastics"])
    sub8 = dff[dff["Sport"].isin(sports_sc) & dff["Height"].notna() & dff["Weight"].notna()]
    fig8 = px.scatter(sub8, x="Height", y="Weight", color="Sport",
                      facet_col="Sex", opacity=0.5,
                      hover_data=["Name","Age","Medal_clean"],
                      title="Height vs Weight by Sport")
    fig8.update_layout(height=460)
    st.plotly_chart(fig8, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7 — Insights
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💡 Insights":
    st.title("💡 Insights & Conclusion")

    for ins in insights_data["insights"]:
        with st.expander(f"#{ins['rank']}  {ins['title']}  —  {ins['number']}", expanded=True):
            st.markdown(f"**Detail:** {ins['detail']}")
            st.success(f"**So what?** {ins['so_what']}")

    st.markdown("---")
    st.subheader("Answer to Project Question")
    st.info(insights_data["conclusion"]["answer_to_project_question"])

    st.subheader("Most Important Factor")
    st.warning(insights_data["conclusion"]["single_most_important_factor"])

    st.subheader("Recommendations")
    for r in insights_data["conclusion"]["recommendations"]:
        st.markdown(f"- {r}")

    st.markdown("---")
    st.subheader("Limitations")
    for l in insights_data["limitations"]:
        st.markdown(f"- {l}")

    st.subheader("Next Steps")
    for n in insights_data["next_steps"]:
        st.markdown(f"- {n}")

    st.markdown("---")
    st.subheader("Plain-English Conclusion")
    st.markdown(insights_data["conclusion"]["plain_english"])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 8 — Country
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🌍 Country":
    st.title("🌍 Country Explorer")

    country = st.selectbox("Select Country",
                           sorted(leaderboard["region"].tolist()), index=0)
    sub_c = dff[dff["region"]==country]
    sub_c_m = sub_c[sub_c["Medal_won"]==1].drop_duplicates(subset=["ID","Event","Year"])

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Entries",  f"{len(sub_c):,}")
    c2.metric("Unique Athletes",f"{sub_c['ID'].nunique():,}")
    c3.metric("Total Medals",   f"{len(sub_c_m):,}")
    if len(sub_c_m)>0:
        c4.metric("Medal Rate",
                  f"{len(sub_c_m)/len(sub_c)*100:.1f}%")

    if len(sub_c_m) > 0:
        # Medals by sport
        sport_m = sub_c_m.groupby(["Sport","Medal_clean"]).size().reset_index(name="Count")
        fig_c1 = px.bar(sport_m, x="Sport", y="Count", color="Medal_clean",
                        color_discrete_map=MEDALS_COLORS, barmode="stack",
                        title=f"{country} — Medals by Sport")
        fig_c1.update_layout(xaxis_tickangle=-40, height=420)
        st.plotly_chart(fig_c1, use_container_width=True)

        # Medal trend over years
        yr_m = sub_c_m.groupby("Year")["Medal_won"].sum().reset_index(name="Medals")
        fig_c2 = px.line(yr_m, x="Year", y="Medals", markers=True,
                         title=f"{country} — Medals per Games")
        st.plotly_chart(fig_c2, use_container_width=True)

        st.subheader("Top Athletes by Medal Count")
        top_ath = (sub_c_m.groupby("Name")["Medal_won"].sum()
                   .reset_index().sort_values("Medal_won", ascending=False).head(10))
        st.dataframe(top_ath, use_container_width=True)
    else:
        st.info("No medals found for this country with current filters.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 9 — Sport Explorer
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏅 Sport Explorer":
    st.title("🏅 Sport Explorer")

    sport = st.selectbox("Select Sport", sorted(dff["Sport"].unique()))
    sub_s = dff[dff["Sport"]==sport]

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Entries",   f"{len(sub_s):,}")
    c2.metric("Athletes",  f"{sub_s['ID'].nunique():,}")
    c3.metric("Countries", f"{sub_s['NOC'].nunique():,}")
    c4.metric("Events",    f"{sub_s['Event'].nunique():,}")

    # Physique
    st.subheader("Physique by Sex")
    st.dataframe(sub_s.groupby("Sex")[["Age","Height","Weight","BMI"]].describe().T.round(2),
                 use_container_width=True)

    # Height vs Weight scatter
    sub_hw = sub_s.dropna(subset=["Height","Weight"])
    fig_s = px.scatter(sub_hw, x="Height", y="Weight", color="Sex",
                       opacity=0.5, trendline="ols",
                       hover_data=["Name","Age","Medal_clean"],
                       title=f"{sport} — Height vs Weight",
                       color_discrete_map={"M":"#3b82d4","F":"#f97316"})
    st.plotly_chart(fig_s, use_container_width=True)

    # Participation over time
    yr_s = sub_s.drop_duplicates(subset=["ID","Year"]).groupby(["Year","Sex"]).size().reset_index(name="Athletes")
    fig_st = px.line(yr_s, x="Year", y="Athletes", color="Sex",
                     markers=True, title=f"{sport} — Athletes per Games",
                     color_discrete_map={"M":"#3b82d4","F":"#f97316"})
    st.plotly_chart(fig_st, use_container_width=True)

    # Top countries in this sport
    st.subheader("Top Countries by Medals in this Sport")
    sport_country = (sub_s[sub_s["Medal_won"]==1]
                     .drop_duplicates(subset=["ID","Event","Year"])
                     .groupby("region")["Medal_won"].sum()
                     .reset_index().sort_values("Medal_won", ascending=False).head(15))
    fig_sc2 = px.bar(sport_country, x="region", y="Medal_won",
                     title=f"Top Countries — {sport} Medals",
                     labels={"Medal_won":"Medals"},
                     color="Medal_won", color_continuous_scale="Blues")
    st.plotly_chart(fig_sc2, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 10 — Athlete Search
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Athlete Search":
    st.title("🔍 Athlete Search")

    name_query = st.text_input("Search athlete name (case-insensitive)")
    if name_query:
        results = df[df["Name"].str.contains(name_query, case=False, na=False)]
        st.write(f"Found **{results['ID'].nunique():,}** athletes matching '{name_query}'")
        st.dataframe(results[["ID","Name","Sex","Age","Height","Weight","Team",
                               "Year","Season","Sport","Event","Medal_clean","region"]],
                     use_container_width=True)
        if len(results) > 0:
            athlete_name = st.selectbox("Select athlete for details",
                                        results["Name"].unique())
            athlete_rows = df[df["Name"]==athlete_name]
            st.subheader(f"Career: {athlete_name}")
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Country", athlete_rows["region"].iloc[0])
            c2.metric("Sex",     athlete_rows["Sex"].iloc[0])
            c3.metric("Games",   athlete_rows["Year"].nunique())
            c4.metric("Medals",  athlete_rows["Medal_won"].sum())
            st.dataframe(athlete_rows[["Year","City","Sport","Event","Medal_clean","Age","Height","Weight"]].sort_values("Year"),
                         use_container_width=True)
    else:
        st.info("Type an athlete name above to search, e.g. 'Phelps', 'Bindra', 'Neeraj'")

# ── Footer ───────────────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.caption("120 Years of Olympic History  |  Source: Kaggle  |  Built with IBM Bob")
