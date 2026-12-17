"""
Section 1 · Data Table
======================
Load, inspect, granularity, primary key, column meanings, coverage, questions.
"""
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

EVENTS = r"c:\Users\ASUS\Downloads\archive\athlete_events.csv"
NOC    = r"c:\Users\ASUS\Downloads\archive\noc_regions.csv"

# ── Load ─────────────────────────────────────────────────────────────────────
df = pd.read_csv(EVENTS, sep=",", encoding="utf-8", na_values=["NA"])
noc = pd.read_csv(NOC, sep=",", encoding="utf-8", lineterminator="\r")

print("=" * 70)
print("1-A  SHAPE")
print("=" * 70)
print(f"athlete_events : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"noc_regions    : {noc.shape[0]:,} rows × {noc.shape[1]} columns")
print(f"Files          : 2 (need to merge on NOC)")

print("\n" + "=" * 70)
print("1-B  HEAD (first 5 rows)")
print("=" * 70)
print(df.head(5).to_string())

print("\n" + "=" * 70)
print("1-C  TAIL (last 5 rows)")
print("=" * 70)
print(df.tail(5).to_string())

print("\n" + "=" * 70)
print("1-D  SAMPLE (10 random rows)")
print("=" * 70)
print(df.sample(10, random_state=42).to_string())

print("\n" + "=" * 70)
print("1-E  GRANULARITY")
print("=" * 70)
print("ONE ROW = one athlete in one event in one Olympic Games.")
print("The same athlete appears multiple times (once per event entered).")
print(f"Example: athlete ID=5 appears {(df['ID']==5).sum()} times (multiple events/Games).")

print("\n" + "=" * 70)
print("1-F  PRIMARY KEY CHECK")
print("=" * 70)
# Candidate: (ID, Event, Games)
pk = df.duplicated(subset=["ID","Event","Games"]).sum()
print(f"Duplicates on (ID, Event, Games)  : {pk:,}")
pk2 = df.duplicated(subset=["Name","Event","Games"]).sum()
print(f"Duplicates on (Name, Event, Games): {pk2:,}")
print("--> (ID, Event, Games) is the closest to a natural key.")
print("  Some duplicates remain from team events (same athlete listed per team slot).")

print("\n" + "=" * 70)
print("1-G  COLUMN MEANINGS")
print("=" * 70)
meanings = {
    "ID"     : "Unique integer identifying an individual athlete across all their appearances",
    "Name"   : "Full name of the athlete (string)",
    "Sex"    : "Gender of the athlete — 'M' (male) or 'F' (female)",
    "Age"    : "Athlete's age in years at the time of the Games (float, NaN if unknown)",
    "Height" : "Athlete's height in centimetres (float, NaN if unknown)",
    "Weight" : "Athlete's weight in kilograms (float, NaN if unknown)",
    "Team"   : "Country/team name as it appeared in the records (string)",
    "NOC"    : "Three-letter National Olympic Committee code (string)",
    "Games"  : "Year + Season string, e.g. '1992 Summer' (string)",
    "Year"   : "Four-digit year of the Games (integer)",
    "Season" : "'Summer' or 'Winter' (string)",
    "City"   : "Host city of the Games (string)",
    "Sport"  : "Sport category, e.g. 'Athletics' (string)",
    "Event"  : "Specific event within a sport, e.g. 'Athletics Women's 100 metres' (string)",
    "Medal"  : "'Gold', 'Silver', 'Bronze', or NaN (did not win a medal)",
}
for col, meaning in meanings.items():
    print(f"  {col:<10} : {meaning}")

print("\n" + "=" * 70)
print("1-H  TIME & PLACE COVERAGE")
print("=" * 70)
print(f"Year range  : {df['Year'].min()} – {df['Year'].max()}")
print(f"Unique Games: {df['Games'].nunique()}")
print(f"Unique cities: {df['City'].nunique()}")
print(f"Unique NOCs : {df['NOC'].nunique()}")
games_list = df[["Year","Games","City"]].drop_duplicates().sort_values("Year")
print("\nAll Games:")
print(games_list.to_string(index=False))

print("\n" + "=" * 70)
print("1-I  ONE-SENTENCE GRANULARITY STATEMENT")
print("=" * 70)
print("\"One row in this table is one athlete's participation in one specific")
print(" event at one specific Olympic Games.\"")

print("\n" + "=" * 70)
print("1-J  3–5 QUESTIONS THIS TABLE CAN ANSWER")
print("=" * 70)
questions = [
    "1. How have athlete body measurements (age, height, weight) changed over 120 years?",
    "2. How has women's participation grown from 1896 to 2016?",
    "3. Which countries have dominated the medal tally, and has that changed over time?",
    "4. How has India performed — which sports, which Games, and trend over time?",
    "5. Do taller/heavier athletes win more medals, and does this differ by sport?",
]
for q in questions:
    print(f"  {q}")

print("\nSection 1 complete.")
