"""
Section 5 · Distribution
=========================
Histograms, box plots, centre & spread, skewness/kurtosis, normality,
outliers, categoricals. Saves charts as PNGs.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats as scipy_stats
import os, warnings
warnings.filterwarnings("ignore")

OUT_DIR = r"d:\projects\IBM\olympics_analysis"
df = pd.read_parquet(os.path.join(OUT_DIR, "athletes_clean.parquet"))

NUM_COLS = ["Age", "Height", "Weight", "BMI"]
PALETTE  = ["#3b82d4","#f97316","#22c55e","#a855f7"]

# ── 5-A  Centre & spread table ───────────────────────────────────────────────
print("=" * 70)
print("5-A  CENTRE & SPREAD TABLE")
print("=" * 70)
rows = []
for col in NUM_COLS:
    s = df[col].dropna()
    sk = scipy_stats.skew(s)
    ku = scipy_stats.kurtosis(s)
    sk_label = "symmetric" if abs(sk) < 0.5 else ("right-skewed" if sk > 0 else "left-skewed")
    rows.append({
        "Column"  : col,
        "Mean"    : round(s.mean(),2),
        "Median"  : round(s.median(),2),
        "Mode"    : round(s.mode()[0],1),
        "Std"     : round(s.std(),2),
        "IQR"     : round(s.quantile(.75)-s.quantile(.25),2),
        "Min"     : round(s.min(),1),
        "Max"     : round(s.max(),1),
        "Skew"    : round(sk,3),
        "Kurtosis": round(ku,3),
        "Shape"   : sk_label,
    })
spread_df = pd.DataFrame(rows)
print(spread_df.to_string(index=False))
spread_df.to_parquet(os.path.join(OUT_DIR, "centre_spread.parquet"), index=False)

# ── 5-B  Normality test (D'Agostino) ────────────────────────────────────────
print("\n5-B  NORMALITY (D'Agostino p-value, sample n=5000)")
for col in NUM_COLS:
    s = df[col].dropna()
    sample = s.sample(min(5000, len(s)), random_state=42)
    stat, p = scipy_stats.normaltest(sample)
    verdict = "normal" if p > 0.05 else "NOT normal"
    print(f"  {col:<10} stat={stat:.1f}  p={p:.2e}  --> {verdict}")

# ── 5-C  Outliers with IQR rule ──────────────────────────────────────────────
print("\n5-C  OUTLIER COUNTS (IQR rule)")
for col in NUM_COLS:
    s = df[col].dropna()
    q1,q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3-q1
    n_low  = (s < q1-1.5*iqr).sum()
    n_high = (s > q3+1.5*iqr).sum()
    n_z3   = (abs((s-s.mean())/s.std()) > 3).sum()
    print(f"  {col:<10} IQR-low={n_low:,}  IQR-high={n_high:,}  |z|>3={n_z3:,}")

# ── 5-D  Histogram + box plot for each numeric column ───────────────────────
print("\n5-D  Saving histogram + box plots ...")
fig, axes = plt.subplots(4, 2, figsize=(14, 16))
fig.suptitle("Distribution of Numeric Columns", fontsize=14, fontweight="bold", y=0.98)

for i, (col, color) in enumerate(zip(NUM_COLS, PALETTE)):
    s = df[col].dropna()
    # Histogram
    ax_h = axes[i][0]
    ax_h.hist(s, bins=50, color=color, edgecolor="white", alpha=0.85)
    ax_h.axvline(s.mean(),   color="#1e3a5f", linestyle="--", linewidth=1.5, label=f"Mean {s.mean():.1f}")
    ax_h.axvline(s.median(), color="#ef4444", linestyle=":",  linewidth=1.5, label=f"Median {s.median():.1f}")
    ax_h.set_title(f"{col} — Histogram", fontsize=11)
    ax_h.set_ylabel("Frequency")
    ax_h.legend(fontsize=8)
    ax_h.grid(axis="y", alpha=0.3)
    # Box plot
    ax_b = axes[i][1]
    ax_b.boxplot(s, vert=False, patch_artist=True,
                 boxprops=dict(facecolor=color, alpha=0.7),
                 medianprops=dict(color="#1e3a5f", linewidth=2),
                 flierprops=dict(marker=".", markersize=1, alpha=0.3))
    ax_b.set_title(f"{col} — Box Plot", fontsize=11)
    ax_b.set_xlabel(col)
    ax_b.grid(axis="x", alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s5_distributions.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s5_distributions.png")

# ── 5-E  Medallists vs non-medallists age distribution ───────────────────────
print("5-E  Saving medallists vs others age distribution ...")
fig, ax = plt.subplots(figsize=(9,4))
bins = np.arange(10, 75, 2)
ax.hist(df[df["Medal_won"]==0]["Age"].dropna(), bins=bins, alpha=0.6,
        color=PALETTE[0], label="No Medal", density=True)
ax.hist(df[df["Medal_won"]==1]["Age"].dropna(), bins=bins, alpha=0.7,
        color=PALETTE[1], label="Medallist", density=True)
ax.set_title("Age Distribution: Medallists vs Non-Medallists", fontsize=13, fontweight="bold")
ax.set_xlabel("Age (years)"); ax.set_ylabel("Density")
ax.legend(); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s5_age_medallist.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s5_age_medallist.png")

# ── 5-F  Categorical value counts bar charts ─────────────────────────────────
print("5-F  Saving categorical value counts ...")
cat_configs = [
    ("Sex",    df["Sex"].value_counts()),
    ("Season", df["Season"].value_counts()),
    ("Medal_clean", df["Medal_clean"].value_counts()),
    ("Age_band", df["Age_band"].value_counts().sort_index()),
]
fig, axes = plt.subplots(2, 2, figsize=(12,8))
fig.suptitle("Categorical Column Distributions", fontsize=13, fontweight="bold")
for ax, (col, vc) in zip(axes.flatten(), cat_configs):
    ax.bar(vc.index.astype(str), vc.values, color=PALETTE[0])
    ax.set_title(col, fontsize=11)
    ax.set_ylabel("Count")
    for j, v in enumerate(vc.values):
        ax.text(j, v + vc.values.max()*0.01, f"{v:,}", ha="center", va="bottom", fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.tick_params(axis="x", rotation=15)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s5_categoricals.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s5_categoricals.png")

# ── 5-G  Top 20 Sports by athlete count ─────────────────────────────────────
print("5-G  Saving top 20 sports ...")
sport_counts = df["Sport"].value_counts().head(20)
fig, ax = plt.subplots(figsize=(9,6))
ax.barh(sport_counts.index[::-1], sport_counts.values[::-1], color=PALETTE[2])
ax.set_title("Top 20 Sports by Athlete Entries", fontsize=13, fontweight="bold")
ax.set_xlabel("Number of Entries")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s5_sports.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s5_sports.png")

# ── 5-H  Log transform for skewed columns ────────────────────────────────────
print("\n5-H  SKEWNESS BEFORE/AFTER LOG TRANSFORM")
for col in ["Weight", "BMI"]:
    s = df[col].dropna()
    sk_before = scipy_stats.skew(s)
    s_log = np.log1p(s)
    sk_after = scipy_stats.skew(s_log)
    print(f"  {col:<10} skew before={sk_before:.3f}  after log1p={sk_after:.3f}")

print("\nSection 5 complete.")
