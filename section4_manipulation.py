"""
Section 4 · Manipulation
=========================
Derived columns, groupby/agg, pivot tables, medals per country, women share, BMI per sport.
Saves aggregated tables for Section 8 (visualisation) and the Streamlit app.
"""
import pandas as pd
import numpy as np
import os, warnings
warnings.filterwarnings("ignore")

OUT_DIR = r"d:\projects\IBM\olympics_analysis"
df = pd.read_parquet(os.path.join(OUT_DIR, "athletes_clean.parquet"))

# ── 4-1  Medal counts — de-duplicated by (ID, Event, Year) ──────────────────
medals = df[df["Medal_won"] == 1].drop_duplicates(subset=["ID","Event","Year"])

# ── 4-2  Medals per country per Games ───────────────────────────────────────
medals_country = (medals
    .groupby(["region","Year","Season"])
    .agg(
        Gold   = ("Medal_clean", lambda x: (x=="Gold").sum()),
        Silver = ("Medal_clean", lambda x: (x=="Silver").sum()),
        Bronze = ("Medal_clean", lambda x: (x=="Bronze").sum()),
        Total  = ("Medal_won",   "sum"),
    )
    .reset_index()
)
print("=== Medals per country per Games (sample) ===")
print(medals_country.sort_values("Total", ascending=False).head(10).to_string(index=False))
medals_country.to_parquet(os.path.join(OUT_DIR, "medals_country_year.parquet"), index=False)

# ── 4-3  All-time medal leaderboard ─────────────────────────────────────────
leaderboard = (medals
    .groupby("region")
    .agg(Gold=("Medal_clean",lambda x:(x=="Gold").sum()),
         Silver=("Medal_clean",lambda x:(x=="Silver").sum()),
         Bronze=("Medal_clean",lambda x:(x=="Bronze").sum()),
         Total=("Medal_won","sum"))
    .reset_index()
    .sort_values("Total", ascending=False)
)
print("\n=== All-time Leaderboard (top 15) ===")
print(leaderboard.head(15).to_string(index=False))
leaderboard.to_parquet(os.path.join(OUT_DIR, "medals_leaderboard.parquet"), index=False)

# ── 4-4  Women's share per year ─────────────────────────────────────────────
# Use unique athletes per Games to avoid event duplication
athletes_per_year = (df
    .drop_duplicates(subset=["ID","Year"])
    .groupby(["Year","Season"])
    .agg(Total=("ID","count"), Female=("Sex", lambda x: (x=="F").sum()))
    .reset_index()
)
athletes_per_year["Women_pct"] = (athletes_per_year["Female"] / athletes_per_year["Total"] * 100).round(1)
print("\n=== Women's Share per Year (Summer Games) ===")
summer = athletes_per_year[athletes_per_year["Season"]=="Summer"][["Year","Total","Female","Women_pct"]]
print(summer.to_string(index=False))
athletes_per_year.to_parquet(os.path.join(OUT_DIR, "women_share_year.parquet"), index=False)

# ── 4-5  BMI per sport (median) ─────────────────────────────────────────────
bmi_sport = (df
    .dropna(subset=["BMI","Sport"])
    .groupby("Sport")
    .agg(
        Median_BMI = ("BMI","median"),
        Mean_BMI   = ("BMI","mean"),
        Count      = ("BMI","count"),
        Median_Height = ("Height","median"),
        Median_Weight = ("Weight","median"),
    )
    .reset_index()
    .sort_values("Median_BMI", ascending=False)
)
print("\n=== BMI per Sport (top 10 highest) ===")
print(bmi_sport.head(10).round(1).to_string(index=False))
print("\n=== BMI per Sport (top 10 lowest) ===")
print(bmi_sport.tail(10).round(1).to_string(index=False))
bmi_sport.to_parquet(os.path.join(OUT_DIR, "bmi_sport.parquet"), index=False)

# ── 4-6  India performance ───────────────────────────────────────────────────
india = df[df["NOC"] == "IND"].copy()
india_medals = medals[medals["NOC"] == "IND"].copy()

india_summary = (india_medals
    .groupby(["Sport","Medal_clean"])
    .size()
    .unstack(fill_value=0)
    .assign(Total=lambda x: x.sum(axis=1))
    .sort_values("Total", ascending=False)
)
print("\n=== India — Medals by Sport ===")
print(india_summary.to_string())

india_year = (india_medals
    .groupby("Year")
    .agg(Total=("Medal_won","sum"))
    .reset_index()
)
print("\n=== India — Medals per Games ===")
print(india_year.to_string(index=False))
india_medals.to_parquet(os.path.join(OUT_DIR, "india_medals.parquet"), index=False)

# ── 4-7  Age/Height/Weight trend over time ───────────────────────────────────
phys_trend = (df
    .drop_duplicates(subset=["ID","Year"])
    .groupby(["Year","Season"])
    .agg(
        Mean_Age    = ("Age","mean"),
        Mean_Height = ("Height","mean"),
        Mean_Weight = ("Weight","mean"),
        Median_BMI  = ("BMI","median"),
        N_athletes  = ("ID","count"),
    )
    .reset_index()
    .round(2)
)
print("\n=== Physical Trend over Time (Summer, last 10 Games) ===")
summer_phys = phys_trend[phys_trend["Season"]=="Summer"].tail(10)
print(summer_phys.to_string(index=False))
phys_trend.to_parquet(os.path.join(OUT_DIR, "physical_trend.parquet"), index=False)

# ── 4-8  Pivot: medal type by country (top 20) ──────────────────────────────
pivot = leaderboard.head(20).set_index("region")[["Gold","Silver","Bronze"]]
print("\n=== Pivot — Medal type by country (top 20) ===")
print(pivot.to_string())

# ── 4-9  Sport-year athlete counts ──────────────────────────────────────────
sport_year = (df
    .drop_duplicates(subset=["ID","Sport","Year"])
    .groupby(["Sport","Year"])
    .agg(Athletes=("ID","count"))
    .reset_index()
)
sport_year.to_parquet(os.path.join(OUT_DIR, "sport_year.parquet"), index=False)

# ── 4-10  Medal rate by sport ────────────────────────────────────────────────
medal_rate = (df
    .groupby("Sport")
    .agg(
        Entries       = ("ID","count"),
        Medal_entries = ("Medal_won","sum"),
    )
    .assign(Medal_rate_pct = lambda x: (x["Medal_entries"]/x["Entries"]*100).round(1))
    .reset_index()
    .sort_values("Medal_rate_pct", ascending=False)
)
print("\n=== Medal Rate by Sport (top 10) ===")
print(medal_rate.head(10).to_string(index=False))
medal_rate.to_parquet(os.path.join(OUT_DIR, "medal_rate_sport.parquet"), index=False)

print("\nSection 4 complete — all aggregated tables saved.")
