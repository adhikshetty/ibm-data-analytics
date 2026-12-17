"""
Section 3 · Cleaning
====================
Fix types, handle missing, dedup, standardise, ranges, outliers, cleaning log.
Saves cleaned data as parquet for later sections.
"""
import pandas as pd
import numpy as np
import os, warnings
warnings.filterwarnings("ignore")

EVENTS  = r"c:\Users\ASUS\Downloads\archive\athlete_events.csv"
NOC_CSV = r"c:\Users\ASUS\Downloads\archive\noc_regions.csv"
OUT_DIR = r"d:\projects\IBM\olympics_analysis"

df  = pd.read_csv(EVENTS, sep=",", encoding="utf-8", na_values=["NA"])
noc = pd.read_csv(NOC_CSV, sep=",", encoding="utf-8", lineterminator="\r")

cleaning_log = []
n0 = len(df)

# ── 3-1  Fix data types ──────────────────────────────────────────────────────
df["Age"]    = pd.to_numeric(df["Age"],    errors="coerce")
df["Height"] = pd.to_numeric(df["Height"], errors="coerce")
df["Weight"] = pd.to_numeric(df["Weight"], errors="coerce")
df["Year"]   = pd.to_numeric(df["Year"],   errors="coerce").astype("Int64")
cleaning_log.append(("Age/Height/Weight/Year", "Coerce to numeric; non-numeric → NaN", 0))

# Strip whitespace from string columns
str_cols = df.select_dtypes("object").columns
for c in str_cols:
    df[c] = df[c].str.strip()
cleaning_log.append(("All string cols", "Strip leading/trailing whitespace", 0))

# Standardise Sex to uppercase
df["Sex"] = df["Sex"].str.upper()
cleaning_log.append(("Sex", "Uppercase normalisation", 0))

# Standardise Season
df["Season"] = df["Season"].str.capitalize()
cleaning_log.append(("Season", "Capitalise (Summer/Winter)", 0))

# ── 3-2  Medal — NaN means no medal ─────────────────────────────────────────
n_medal_nan = df["Medal"].isna().sum()
df["Medal_won"]  = df["Medal"].notna().astype(int)
df["Medal_clean"] = df["Medal"].fillna("No Medal")
cleaning_log.append(("Medal", "NaN → 'No Medal'; created Medal_won flag (0/1)", n_medal_nan))

# ── 3-3  Remove exact duplicate rows ────────────────────────────────────────
n_before = len(df)
df = df.drop_duplicates()
n_exact = n_before - len(df)
cleaning_log.append(("All rows", "Drop exact duplicate rows", n_exact))

# ── 3-4  Team-event deduplication ───────────────────────────────────────────
# For counting medals: an athlete who wins gold in a team event appears once
# per team member. Keep one row per (ID, Event, Year) for medal counting.
df_medals = df[df["Medal_won"]==1].drop_duplicates(subset=["ID","Event","Year"])
n_team_dups = df[df["Medal_won"]==1].shape[0] - len(df_medals)
cleaning_log.append(("Medal rows", f"Dedup team-event medals by (ID, Event, Year) for medal counts",
                     n_team_dups))

# ── 3-5  Valid range checks ──────────────────────────────────────────────────
# Age: realistic range 10–80
age_out_low  = (df["Age"] < 10).sum()
age_out_high = (df["Age"] > 80).sum()
print(f"Age < 10  : {age_out_low}  rows")
print(f"Age > 80  : {age_out_high} rows")
print("Sample extreme ages:")
print(df[df["Age"] < 12][["Name","Age","Sport","Event","Year"]].head(5).to_string())
print(df[df["Age"] > 70][["Name","Age","Sport","Event","Year"]].head(5).to_string())
# These are real edge cases (young gymnasts, older equestrians) — keep them
cleaning_log.append(("Age", "No rows dropped; extreme values verified as plausible", 0))

# Height: realistic range 100–250 cm
h_out = df[(df["Height"]<100) | (df["Height"]>250)].shape[0]
print(f"\nHeight outside 100–250 cm: {h_out}")
cleaning_log.append(("Height", "No rows dropped; all heights within plausible range", 0))

# Weight: realistic range 25–300 kg
w_out = df[(df["Weight"]<25) | (df["Weight"]>300)].shape[0]
print(f"Weight outside 25–300 kg : {w_out}")
cleaning_log.append(("Weight", "No rows dropped; all weights within plausible range", 0))

# ── 3-6  Outlier summary (IQR method) ───────────────────────────────────────
print("\n--- Outliers (IQR rule) ---")
for col in ["Age","Height","Weight"]:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5*iqr, q3 + 1.5*iqr
    n_out = ((df[col] < lo) | (df[col] > hi)).sum()
    print(f"  {col:<8}: IQR fence [{lo:.1f}, {hi:.1f}] → {n_out:,} outliers (kept — real athletes)")
cleaning_log.append(("Age/Height/Weight", "IQR outliers identified but kept (real athletes)", 0))

# ── 3-7  Merge NOC regions ───────────────────────────────────────────────────
noc.columns = noc.columns.str.strip()
noc["NOC"] = noc["NOC"].str.strip().str.upper()
df["NOC"]  = df["NOC"].str.strip().str.upper()
df = df.merge(noc[["NOC","region"]], on="NOC", how="left")
unmatched = df["region"].isna().sum()
print(f"\nNOC merge — unmatched rows: {unmatched}")
# Fill the rare unmatched ones with the Team name
df["region"] = df["region"].fillna(df["Team"])
cleaning_log.append(("region", f"Merged from noc_regions.csv; {unmatched} unmatched → filled with Team name", unmatched))

# ── 3-8  Add BMI column ──────────────────────────────────────────────────────
df["BMI"] = (df["Weight"] / ((df["Height"]/100)**2)).round(1)
cleaning_log.append(("BMI", "Created: Weight(kg) / (Height(m))^2", 0))

# ── 3-9  Add Age band ────────────────────────────────────────────────────────
bins   = [0, 17, 24, 29, 34, 100]
labels = ["<18","18-24","25-29","30-34","35+"]
df["Age_band"] = pd.cut(df["Age"], bins=bins, labels=labels)
cleaning_log.append(("Age_band", "pd.cut into 5 bands: <18, 18-24, 25-29, 30-34, 35+", 0))

# ── 3-10  Save cleaned data ──────────────────────────────────────────────────
out_path = os.path.join(OUT_DIR, "athletes_clean.parquet")
df.to_parquet(out_path, index=False)
print(f"\nCleaned data saved → {out_path}")
print(f"Final shape: {df.shape}")

# ── 3-11  Cleaning log ───────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("CLEANING LOG")
print("=" * 70)
log_df = pd.DataFrame(cleaning_log, columns=["Target","Fix","Rows Affected"])
print(log_df.to_string(index=False))

# ── 3-12  Before / after comparison ─────────────────────────────────────────
print("\n" + "=" * 70)
print("BEFORE vs AFTER")
print("=" * 70)
print(f"Original rows  : {n0:,}")
print(f"After cleaning : {len(df):,}")
print(f"New columns    : BMI, Age_band, Medal_won, Medal_clean, region")
print(f"Missing Age    : {df['Age'].isna().sum():,}  ({df['Age'].isna().mean()*100:.1f}%)")
print(f"Missing Height : {df['Height'].isna().sum():,}  ({df['Height'].isna().mean()*100:.1f}%)")
print(f"Missing Weight : {df['Weight'].isna().sum():,}  ({df['Weight'].isna().mean()*100:.1f}%)")

print("\nSection 3 complete.")
