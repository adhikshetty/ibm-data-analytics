"""
Section 2 · Profile & Data Description
=======================================
df.info(), profile table, classify columns, duplicates, describe, missing map,
data dictionary, per-column profiling.
"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

EVENTS = r"c:\Users\ASUS\Downloads\archive\athlete_events.csv"
NOC    = r"c:\Users\ASUS\Downloads\archive\noc_regions.csv"

df  = pd.read_csv(EVENTS, sep=",", encoding="utf-8", na_values=["NA"])
noc = pd.read_csv(NOC, sep=",", encoding="utf-8", lineterminator="\r")

n = len(df)

print("=" * 70)
print("2-A  df.info()")
print("=" * 70)
df.info(memory_usage="deep")

print("\n" + "=" * 70)
print("2-B  PROFILE TABLE — dtype · missing% · unique count · example")
print("=" * 70)
rows = []
col_types = {
    "ID"    : "ID / integer key",
    "Name"  : "free text",
    "Sex"   : "categorical nominal (binary)",
    "Age"   : "numeric continuous",
    "Height": "numeric continuous",
    "Weight": "numeric continuous",
    "Team"  : "categorical nominal",
    "NOC"   : "categorical nominal (code)",
    "Games" : "categorical nominal (composite)",
    "Year"  : "numeric discrete (ordinal year)",
    "Season": "categorical nominal (binary)",
    "City"  : "categorical nominal",
    "Sport" : "categorical nominal",
    "Event" : "categorical nominal",
    "Medal" : "categorical ordinal (Gold > Silver > Bronze > NaN)",
}
for col in df.columns:
    missing_pct = df[col].isna().mean() * 100
    unique_cnt  = df[col].nunique(dropna=True)
    example     = df[col].dropna().iloc[0] if df[col].notna().any() else "—"
    rows.append({
        "Column"     : col,
        "dtype"      : str(df[col].dtype),
        "Missing %"  : f"{missing_pct:.1f}%",
        "Unique"     : unique_cnt,
        "Example"    : str(example)[:40],
        "Day-1 Type" : col_types.get(col, "?"),
    })
profile = pd.DataFrame(rows)
print(profile.to_string(index=False))

print("\n" + "=" * 70)
print("2-C  DUPLICATE ROWS")
print("=" * 70)
exact_dups = df.duplicated().sum()
id_dups    = df.duplicated(subset=["ID","Event","Games"]).sum()
print(f"Exact duplicate rows            : {exact_dups:,}")
print(f"Duplicates on (ID, Event, Games): {id_dups:,}")
print(f"Unique athlete IDs              : {df['ID'].nunique():,}")

print("\n" + "=" * 70)
print("2-D  NUMERIC SUMMARY — describe().T")
print("=" * 70)
num_cols = ["Age","Height","Weight","Year"]
print(df[num_cols].describe().T.round(2).to_string())

print("\n" + "=" * 70)
print("2-E  CATEGORICAL SUMMARY — describe(include='object').T")
print("=" * 70)
print(df.select_dtypes("object").describe().T.to_string())

print("\n" + "=" * 70)
print("2-F  MISSING VALUE MAP")
print("=" * 70)
miss = df.isna().sum()
miss_pct = (miss / n * 100).round(1)
miss_df = pd.DataFrame({"missing_count": miss, "missing_%": miss_pct})
miss_df = miss_df[miss_df["missing_count"] > 0].sort_values("missing_%", ascending=False)
print(miss_df.to_string())

print("\n" + "=" * 70)
print("2-G  CO-MISSING ANALYSIS")
print("=" * 70)
print("Rows missing Age AND Height AND Weight:")
both = df[df["Age"].isna() & df["Height"].isna() & df["Weight"].isna()].shape[0]
print(f"  {both:,}  ({both/n*100:.1f}%)")
print("Rows missing at least one of Age/Height/Weight:")
any_miss = df[df[["Age","Height","Weight"]].isna().any(axis=1)].shape[0]
print(f"  {any_miss:,}  ({any_miss/n*100:.1f}%)")
print("Medal NaN means 'no medal won' (not truly missing).")

print("\n" + "=" * 70)
print("2-H  PER-COLUMN PROFILE — KEY COLUMNS")
print("=" * 70)
for col in df.columns:
    print(f"\n--- {col} ---")
    s = df[col]
    print(f"  dtype         : {s.dtype}")
    print(f"  non-null      : {s.notna().sum():,}  ({s.notna().mean()*100:.1f}%)")
    print(f"  null          : {s.isna().sum():,}  ({s.isna().mean()*100:.1f}%)")
    print(f"  unique values : {s.nunique(dropna=True):,}")
    if s.dtype in [np.float64, np.int64]:
        print(f"  min  : {s.min()}")
        print(f"  max  : {s.max()}")
        print(f"  mean : {s.mean():.2f}")
        print(f"  std  : {s.std():.2f}")
    else:
        vc = s.value_counts()
        print(f"  top 5 values  :")
        print(vc.head(5).to_string())

print("\n" + "=" * 70)
print("2-I  DATA DICTIONARY")
print("=" * 70)
dd = [
    ("ID",     "Unique athlete identifier",         "integer",  "—",           "None — always present"),
    ("Name",   "Full name of athlete",              "string",   "—",           "0.0% missing"),
    ("Sex",    "Gender (M/F)",                      "binary",   "—",           "0.0% missing"),
    ("Age",    "Age at Games",                      "float",    "years",       "3.5% missing"),
    ("Height", "Body height",                       "float",    "cm",          "22.2% missing (older Games)"),
    ("Weight", "Body weight",                       "float",    "kg",          "23.2% missing (older Games)"),
    ("Team",   "Country/team label",                "string",   "—",           "Some multi-country teams e.g. 'Denmark/Sweden'"),
    ("NOC",    "3-letter Olympic committee code",   "string",   "—",           "0.0% missing; use to join noc_regions"),
    ("Games",  "Year + Season",                     "string",   "—",           "Redundant (Year+Season already separate)"),
    ("Year",   "Olympic year",                      "integer",  "year",        "0.0% missing; range 1896–2016"),
    ("Season", "Summer or Winter",                  "binary",   "—",           "0.0% missing"),
    ("City",   "Host city",                         "string",   "—",           "0.0% missing"),
    ("Sport",  "Sport category",                    "string",   "—",           "0.0% missing"),
    ("Event",  "Specific event",                    "string",   "—",           "0.0% missing"),
    ("Medal",  "Gold/Silver/Bronze or NaN",         "ordinal",  "—",           "85.4% NaN = did not medal"),
]
print(f"{'Column':<10} {'Meaning':<40} {'Type':<10} {'Unit':<8} {'Problems/Notes'}")
print("-" * 90)
for row in dd:
    print(f"{row[0]:<10} {row[1]:<40} {row[2]:<10} {row[3]:<8} {row[4]}")

print("\nSection 2 complete.")
