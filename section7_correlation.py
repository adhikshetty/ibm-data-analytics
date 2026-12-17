"""
Section 7 · Correlation
========================
Pearson & Spearman heatmaps, top pairs, scatter+trendline,
numeric vs category, crosstab, pair plot, height vs weight per sport.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats as scipy_stats
import os, warnings
warnings.filterwarnings("ignore")

OUT_DIR = r"d:\projects\IBM\olympics_analysis"
df = pd.read_parquet(os.path.join(OUT_DIR, "athletes_clean.parquet"))

NUM_COLS = ["Age","Height","Weight","BMI","Year","Medal_won"]

# ── 7-A  Pearson & Spearman correlation heatmaps ────────────────────────────
print("7-A  Saving correlation heatmaps ...")
sub = df[NUM_COLS].dropna()
pearson  = sub.corr(method="pearson").round(3)
spearman = sub.corr(method="spearman").round(3)

print("\nPearson correlation matrix:")
print(pearson.to_string())
print("\nSpearman correlation matrix:")
print(spearman.to_string())

fig, axes = plt.subplots(1,2, figsize=(14,6))
for ax, corr_mat, title in zip(axes,
        [pearson, spearman], ["Pearson", "Spearman"]):
    mask = np.triu(np.ones_like(corr_mat, dtype=bool))
    sns.heatmap(corr_mat, mask=mask, annot=True, fmt=".2f",
                cmap="coolwarm", center=0, vmin=-1, vmax=1,
                linewidths=0.5, ax=ax,
                annot_kws={"size":9})
    ax.set_title(f"{title} Correlation", fontsize=12, fontweight="bold")
    ax.tick_params(axis="both", labelsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s7_correlation_heatmaps.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s7_correlation_heatmaps.png")

# ── 7-B  Top 10 strongest pairs ─────────────────────────────────────────────
print("\n7-B  TOP 10 STRONGEST PAIRS (by |Pearson r|)")
pairs = []
cols = pearson.columns.tolist()
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        r = pearson.iloc[i,j]
        pairs.append({"Col1":cols[i], "Col2":cols[j], "r":r, "|r|":abs(r)})
pairs_df = pd.DataFrame(pairs).sort_values("|r|", ascending=False)

strength = lambda r: "very strong" if r>0.8 else ("strong" if r>0.6 else
           ("moderate" if r>0.4 else ("weak" if r>0.2 else "negligible")))
pairs_df["Strength"] = pairs_df["|r|"].apply(strength)
print(pairs_df.head(10).to_string(index=False))

# ── 7-C  Scatter + trendlines for top 3 pairs ───────────────────────────────
print("\n7-C  Saving scatter + trendline plots for top 3 pairs ...")
top3 = pairs_df.head(3)[["Col1","Col2"]].values.tolist()
fig, axes = plt.subplots(1,3, figsize=(15,5))
for ax, (c1,c2) in zip(axes, top3):
    sub2 = df[[c1,c2]].dropna().sample(min(3000, len(df)), random_state=42)
    ax.scatter(sub2[c1], sub2[c2], alpha=0.15, s=8, color="#3b82d4")
    slope, intercept, r, p, _ = scipy_stats.linregress(sub2[c1], sub2[c2])
    x_line = np.array([sub2[c1].min(), sub2[c1].max()])
    ax.plot(x_line, slope*x_line+intercept, color="#ef4444", linewidth=2)
    ax.set_title(f"{c1} vs {c2}\nr={r:.3f}", fontsize=11, fontweight="bold")
    ax.set_xlabel(c1); ax.set_ylabel(c2)
    ax.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s7_scatter_trendlines.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s7_scatter_trendlines.png")

# ── 7-D  Height by Sport (box plot, top 10 sports by count) ─────────────────
print("7-D  Saving height by sport box plot ...")
top_sports = df["Sport"].value_counts().head(10).index.tolist()
sub_sport = df[df["Sport"].isin(top_sports) & df["Height"].notna()]
fig, ax = plt.subplots(figsize=(12,5))
sport_order = (sub_sport.groupby("Sport")["Height"].median().sort_values(ascending=False).index)
groups = [sub_sport[sub_sport["Sport"]==s]["Height"].values for s in sport_order]
bp = ax.boxplot(groups, tick_labels=sport_order, patch_artist=True, vert=True,
                flierprops=dict(marker=".", markersize=1, alpha=0.3))
for patch in bp["boxes"]:
    patch.set_facecolor("#3b82d4"); patch.set_alpha(0.6)
ax.set_title("Height Distribution by Sport (Top 10 Sports)", fontsize=12, fontweight="bold")
ax.set_ylabel("Height (cm)")
ax.tick_params(axis="x", rotation=30)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s7_height_by_sport.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s7_height_by_sport.png")

# ── 7-E  Category vs category: Sex vs Medal (crosstab) ──────────────────────
print("\n7-E  SEX vs MEDAL CROSSTAB (row %)")
ct = pd.crosstab(df["Sex"], df["Medal_clean"], normalize="index").round(3)*100
print(ct.to_string())
chi2, p_chi, dof, _ = scipy_stats.chi2_contingency(
    pd.crosstab(df["Sex"], df["Medal_clean"]))
n_total = len(df)
cramers_v = np.sqrt(chi2 / (n_total*(min(ct.shape)-1)))
print(f"\nchi2={chi2:.1f}  p={p_chi:.2e}  Cramer's V={cramers_v:.4f}")

# ── 7-F  Pair plot: Age, Height, Weight, BMI (sample, coloured by Sex) ───────
print("\n7-F  Saving pair plot ...")
pair_data = df[["Age","Height","Weight","BMI","Sex"]].dropna().sample(2000, random_state=42)
fig, axes = plt.subplots(4,4, figsize=(14,14))
pair_cols = ["Age","Height","Weight","BMI"]
colors = {"M":"#3b82d4","F":"#f97316"}
for i, ci in enumerate(pair_cols):
    for j, cj in enumerate(pair_cols):
        ax = axes[i][j]
        if i == j:
            for sex, col in colors.items():
                s = pair_data[pair_data["Sex"]==sex][ci]
                ax.hist(s, bins=25, alpha=0.6, color=col, density=True)
            ax.set_title(ci, fontsize=9)
        else:
            for sex, col in colors.items():
                sub3 = pair_data[pair_data["Sex"]==sex]
                ax.scatter(sub3[cj], sub3[ci], alpha=0.15, s=5, color=col)
        if i == 3: ax.set_xlabel(cj, fontsize=8)
        if j == 0: ax.set_ylabel(ci, fontsize=8)
        ax.tick_params(labelsize=7)
# Legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=colors["M"], label="Male"),
                   Patch(facecolor=colors["F"], label="Female")]
fig.legend(handles=legend_elements, loc="upper right", fontsize=10)
fig.suptitle("Pair Plot: Age, Height, Weight, BMI  (coloured by Sex)", fontsize=13, y=0.99)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s7_pair_plot.png"), dpi=110, bbox_inches="tight")
plt.close()
print("  Saved s7_pair_plot.png")

# ── 7-G  Height vs Weight per Sport (scatter, 6 key sports) ─────────────────
print("7-G  Saving height vs weight per sport ...")
key_sports = ["Athletics","Swimming","Weightlifting","Gymnastics","Basketball","Judo"]
fig, axes = plt.subplots(2,3, figsize=(15,9))
for ax, sport in zip(axes.flatten(), key_sports):
    sub4 = df[(df["Sport"]==sport) & df["Height"].notna() & df["Weight"].notna()]
    for sex, col in [("M","#3b82d4"),("F","#f97316")]:
        s = sub4[sub4["Sex"]==sex]
        ax.scatter(s["Height"], s["Weight"], alpha=0.25, s=10, color=col,
                   label="M" if sex=="M" else "F")
    ax.set_title(sport, fontsize=10, fontweight="bold")
    ax.set_xlabel("Height (cm)"); ax.set_ylabel("Weight (kg)")
    ax.grid(alpha=0.2)
    ax.legend(fontsize=8)
fig.suptitle("Height vs Weight by Sport", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "s7_height_weight_sport.png"), dpi=130, bbox_inches="tight")
plt.close()
print("  Saved s7_height_weight_sport.png")

# ── 7-H  Multicollinearity check ────────────────────────────────────────────
print("\n7-H  MULTICOLLINEARITY CHECK (|r| > 0.8)")
high_corr = pairs_df[pairs_df["|r|"] > 0.8][["Col1","Col2","r"]]
if len(high_corr) > 0:
    print(high_corr.to_string(index=False))
    print("WARNING: These pairs are highly correlated — do not use both in regression.")
else:
    print("No pairs with |r| > 0.8 — no multicollinearity concern.")

print("\n7-I  ONE-LINE NOTES ON STRONG PAIRS")
for _, row in pairs_df.head(5).iterrows():
    r = row["r"]
    direction = "positive" if r>0 else "negative"
    print(f"  {row['Col1']} vs {row['Col2']}: r={r:.3f} ({direction} {row['Strength']}) "
          f"-- correlation, not proof of cause, because both may reflect sport-type selection.")

print("\nSection 7 complete.")
