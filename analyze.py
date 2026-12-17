"""
Olympic Games Data Analysis
Generates charts as base64-encoded images and a JSON summary
for embedding into an HTML report.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")           # non-interactive backend – no display needed
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import json, base64, io, warnings
warnings.filterwarnings("ignore")

# ── Paths ────────────────────────────────────────────────────────────────────
EVENTS_CSV  = r"c:\Users\ASUS\Downloads\archive\athlete_events.csv"
NOC_CSV     = r"c:\Users\ASUS\Downloads\archive\noc_regions.csv"
OUTPUT_JSON = r"d:\projects\IBM\olympics_analysis\results.json"

# ── Helpers ──────────────────────────────────────────────────────────────────
def fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

PALETTE = ["#3b82d4","#f97316","#22c55e","#a855f7","#ec4899",
           "#14b8a6","#f59e0b","#64748b","#ef4444","#06b6d4"]

# ── 1. Load & merge ──────────────────────────────────────────────────────────
print("Loading data …")
df  = pd.read_csv(EVENTS_CSV)
noc = pd.read_csv(NOC_CSV)
# normalise column names
noc.columns = noc.columns.str.strip()
df = df.merge(noc[["NOC","region"]], on="NOC", how="left")

# ── 2. Cleaning ──────────────────────────────────────────────────────────────
print("Cleaning …")
raw_rows      = len(df)
raw_missing   = df.isnull().sum().to_dict()

# Age / Height / Weight: keep NaN for stats but flag counts
df["Age"]    = pd.to_numeric(df["Age"],    errors="coerce")
df["Height"] = pd.to_numeric(df["Height"], errors="coerce")
df["Weight"] = pd.to_numeric(df["Weight"], errors="coerce")

# Medal: fill NA → 'No Medal'
df["Medal_flag"] = df["Medal"].notna()
df["Medal"]      = df["Medal"].fillna("No Medal")

# Drop duplicate athlete-event entries (same athlete, same event, same year)
df_clean = df.drop_duplicates(subset=["Name","Event","Year"])
clean_rows = len(df_clean)

missing_pct = {k: round(v / raw_rows * 100, 1) for k,v in raw_missing.items()}

# ── 3. Summary statistics ────────────────────────────────────────────────────
print("Computing statistics …")
stats = {
    "total_records":        int(raw_rows),
    "after_dedup":          int(clean_rows),
    "unique_athletes":      int(df_clean["ID"].nunique()),
    "unique_countries":     int(df_clean["NOC"].nunique()),
    "unique_sports":        int(df_clean["Sport"].nunique()),
    "unique_events":        int(df_clean["Event"].nunique()),
    "year_range":           [int(df_clean["Year"].min()), int(df_clean["Year"].max())],
    "total_medals":         int(df["Medal_flag"].sum()),
    "pct_missing_age":      missing_pct.get("Age", 0),
    "pct_missing_height":   missing_pct.get("Height", 0),
    "pct_missing_weight":   missing_pct.get("Weight", 0),
    "avg_age":              round(float(df_clean["Age"].mean()), 1),
    "avg_height_cm":        round(float(df_clean["Height"].mean()), 1),
    "avg_weight_kg":        round(float(df_clean["Weight"].mean()), 1),
    "pct_male":             round(df_clean[df_clean["Sex"]=="M"].shape[0] / clean_rows * 100, 1),
    "pct_female":           round(df_clean[df_clean["Sex"]=="F"].shape[0] / clean_rows * 100, 1),
}

# ── 4. Charts ────────────────────────────────────────────────────────────────
charts = {}

# 4-A  Participation over time (Summer vs Winter)
print("Chart 1 – Participation over time …")
part = df_clean.groupby(["Year","Season"])["ID"].nunique().unstack(fill_value=0).reset_index()
fig, ax = plt.subplots(figsize=(9,4))
if "Summer" in part.columns:
    ax.plot(part["Year"], part["Summer"], marker="o", color=PALETTE[0], label="Summer", linewidth=2)
if "Winter" in part.columns:
    ax.plot(part["Year"], part["Winter"], marker="s", color=PALETTE[1], label="Winter", linewidth=2)
ax.set_title("Athlete Participation Over Time", fontsize=13, fontweight="bold")
ax.set_xlabel("Year"); ax.set_ylabel("Number of Athletes")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{int(x):,}"))
ax.legend(); ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
charts["participation_over_time"] = fig_to_b64(fig)

# 4-B  Gender split over time
print("Chart 2 – Gender split …")
gender = df_clean.groupby(["Year","Sex"])["ID"].nunique().unstack(fill_value=0).reset_index()
fig, ax = plt.subplots(figsize=(9,4))
if "M" in gender.columns:
    ax.area = ax.stackplot(gender["Year"], gender.get("M",0), gender.get("F",0),
                           labels=["Male","Female"], colors=[PALETTE[0], PALETTE[3]], alpha=0.7)
ax.set_title("Male vs Female Athletes Over Time", fontsize=13, fontweight="bold")
ax.set_xlabel("Year"); ax.set_ylabel("Number of Athletes")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{int(x):,}"))
ax.legend(loc="upper left"); ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
charts["gender_over_time"] = fig_to_b64(fig)

# 4-C  Top 15 countries by total medals
print("Chart 3 – Top 15 countries by medals …")
medals_df = df[df["Medal_flag"] == True]
top_countries = (medals_df.groupby("region")["Medal_flag"]
                 .sum().sort_values(ascending=False).head(15))
fig, ax = plt.subplots(figsize=(9,5))
bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1], color=PALETTE[0])
ax.set_title("Top 15 Countries by Total Medals", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Medals")
for bar in bars:
    ax.text(bar.get_width()+10, bar.get_y()+bar.get_height()/2,
            f"{int(bar.get_width()):,}", va="center", fontsize=8)
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
charts["top_countries_medals"] = fig_to_b64(fig)

# 4-D  Medal type breakdown for top 10 countries
print("Chart 4 – Medal breakdown …")
medal_types = (medals_df[medals_df["Medal"].isin(["Gold","Silver","Bronze"])]
               .groupby(["region","Medal"])["Medal_flag"].sum().unstack(fill_value=0))
top10 = medal_types.sum(axis=1).sort_values(ascending=False).head(10).index
medal_types = medal_types.loc[top10]
fig, ax = plt.subplots(figsize=(10,5))
x = np.arange(len(top10))
w = 0.25
medal_colors = {"Gold":"#f59e0b","Silver":"#9ca3af","Bronze":"#b45309"}
for i, m in enumerate(["Gold","Silver","Bronze"]):
    if m in medal_types.columns:
        ax.bar(x + i*w, medal_types[m], w, label=m, color=medal_colors[m])
ax.set_xticks(x + w); ax.set_xticklabels(top10, rotation=30, ha="right")
ax.set_title("Gold / Silver / Bronze Breakdown – Top 10 Countries", fontsize=13, fontweight="bold")
ax.set_ylabel("Count"); ax.legend(); ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
charts["medal_breakdown"] = fig_to_b64(fig)

# 4-E  Age distribution
print("Chart 5 – Age distribution …")
fig, ax = plt.subplots(figsize=(8,4))
df_clean["Age"].dropna().plot.hist(bins=40, color=PALETTE[0], edgecolor="white", ax=ax)
ax.axvline(stats["avg_age"], color=PALETTE[1], linestyle="--", linewidth=2,
           label=f"Mean = {stats['avg_age']}")
ax.set_title("Age Distribution of Olympic Athletes", fontsize=13, fontweight="bold")
ax.set_xlabel("Age"); ax.set_ylabel("Frequency")
ax.legend(); ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
charts["age_distribution"] = fig_to_b64(fig)

# 4-F  Top 15 sports by number of events
print("Chart 6 – Sports by events …")
sports_events = (df_clean.groupby("Sport")["Event"].nunique()
                 .sort_values(ascending=False).head(15))
fig, ax = plt.subplots(figsize=(9,5))
bars = ax.barh(sports_events.index[::-1], sports_events.values[::-1],
               color=PALETTE[2])
ax.set_title("Top 15 Sports by Number of Events", fontsize=13, fontweight="bold")
ax.set_xlabel("Number of Distinct Events")
for bar in bars:
    ax.text(bar.get_width()+0.3, bar.get_y()+bar.get_height()/2,
            str(int(bar.get_width())), va="center", fontsize=8)
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
charts["sports_by_events"] = fig_to_b64(fig)

# 4-G  Height vs Weight scatter (sample 3000)
print("Chart 7 – Height vs Weight …")
sample = df_clean[["Height","Weight","Sex","Medal"]].dropna(subset=["Height","Weight"]).sample(
    min(3000, df_clean[["Height","Weight"]].dropna().shape[0]), random_state=42)
fig, ax = plt.subplots(figsize=(7,5))
for sex, col in [("M", PALETTE[0]), ("F", PALETTE[3])]:
    s = sample[sample["Sex"]==sex]
    ax.scatter(s["Height"], s["Weight"], alpha=0.3, s=12, color=col,
               label="Male" if sex=="M" else "Female")
ax.set_title("Height vs Weight (sample of athletes)", fontsize=13, fontweight="bold")
ax.set_xlabel("Height (cm)"); ax.set_ylabel("Weight (kg)")
ax.legend(); ax.grid(alpha=0.2)
fig.tight_layout()
charts["height_vs_weight"] = fig_to_b64(fig)

# 4-H  Pie – Summer vs Winter participation share
print("Chart 8 – Summer vs Winter share …")
sw = df_clean["Season"].value_counts()
fig, ax = plt.subplots(figsize=(5,4))
ax.pie(sw.values, labels=sw.index, autopct="%1.1f%%",
       colors=[PALETTE[0], PALETTE[1]], startangle=90,
       wedgeprops={"edgecolor":"white","linewidth":2})
ax.set_title("Participation Share\nSummer vs Winter", fontsize=13, fontweight="bold")
fig.tight_layout()
charts["summer_vs_winter"] = fig_to_b64(fig)

# ── 5. Top 10 athletes by medals ─────────────────────────────────────────────
top_athletes = (df[df["Medal_flag"]==True]
                .groupby(["Name","region"])["Medal_flag"]
                .sum().reset_index()
                .rename(columns={"Medal_flag":"Medals","region":"Country"})
                .sort_values("Medals", ascending=False)
                .head(10)
                .to_dict(orient="records"))
for r in top_athletes:
    r["Medals"] = int(r["Medals"])

# ── 6. Write JSON output ──────────────────────────────────────────────────────
print("Writing results.json …")
output = {
    "stats":        stats,
    "charts":       charts,
    "top_athletes": top_athletes,
}
with open(OUTPUT_JSON, "w") as f:
    json.dump(output, f)

print("Done! results.json written.")
