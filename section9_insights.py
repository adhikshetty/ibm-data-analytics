"""
Section 9 · Insights & Conclusion
===================================
5 numbered insights + limitations + next steps + plain-English conclusion.
Saves a JSON for the Streamlit insights page.
"""
import json, os

OUT_DIR = r"d:\projects\IBM\olympics_analysis"

insights = [
    {
        "rank": 1,
        "title": "Women's participation exploded from 0% → 45% in 120 years",
        "number": "45.0%",
        "detail": (
            "In 1896 no women competed. By 2016, 45% of Summer Olympic athletes were female. "
            "The sharpest acceleration happened after 1976 (20.7%) → 1996 (34.0%), "
            "coinciding with the IOC's formal gender-equality policies."
        ),
        "so_what": (
            "Sport governing bodies have made real progress, but parity is not yet reached. "
            "The trend suggests ~50/50 by 2024–2028 if current growth holds."
        ),
        "chart": "s8_women_line.png",
    },
    {
        "rank": 2,
        "title": "USA, Russia, Germany own 55% of all Olympic medals",
        "number": "55%",
        "detail": (
            "USA: 5,637 medals (Gold 2,638 | Silver 1,641 | Bronze 1,358). "
            "Russia: 3,947. Germany: 3,756. "
            "These three countries account for 11,340 out of 20,560 total unique medals awarded."
        ),
        "so_what": (
            "Medal dominance is heavily concentrated. For smaller nations, winning even one "
            "medal requires extraordinary effort — context matters when evaluating national programmes."
        ),
        "chart": "s8_top_countries_bar.png",
    },
    {
        "rank": 3,
        "title": "India won 197 medals — 88% from field hockey alone",
        "number": "88%",
        "detail": (
            "India's 173 of 197 medals came from Hockey, including 8 consecutive golds "
            "(1928–1980). After hockey declined, India struggled — only 1 medal "
            "per Games in 1996, 2000, 2004. The 2008 Abhinav Bindra gold in Shooting "
            "and 2012 bronze in Wrestling show diversification is slowly happening."
        ),
        "so_what": (
            "India is essentially a one-sport Olympic story. Diversifying investment across "
            "athletics, wrestling, badminton, and shooting is critical for future medal growth."
        ),
        "chart": "s8_india_bar.png",
    },
    {
        "rank": 4,
        "title": "Height is the strongest physical predictor of medals in Swimming (Cohen's d=0.44)",
        "number": "d = 0.44",
        "detail": (
            "In Swimming, medallists averaged 180.8 cm vs non-medallists 177.6 cm "
            "(t-test p < 0.0001). Logistic regression confirms Height has the highest "
            "standardised coefficient (+0.19) among Age, Height, and Weight. "
            "Effect size d=0.44 is medium-sized."
        ),
        "so_what": (
            "Height gives a biomechanical advantage in Swimming. Talent-identification "
            "programmes can weight height, but it is not destiny — training and technique dominate."
        ),
        "chart": "s7_height_weight_sport.png",
    },
    {
        "rank": 5,
        "title": "Average athlete age rose by 1 year per decade (24.4 → 26.4 since 1980)",
        "number": "+2 years",
        "detail": (
            "Mean Summer athlete age: 24.45 in 1980 → 26.38 in 2016. "
            "Simultaneously, mean height has stayed nearly flat (177.2 → 176.7 cm), "
            "while mean weight has fallen slightly (73.3 → 71.9 kg). "
            "BMI median dropped from 22.9 to 22.4."
        ),
        "so_what": (
            "Athletes are maturing later and leaner. This likely reflects more systematic "
            "youth development, delayed peak performance ages in technical/endurance sports, "
            "and improved sports science and nutrition."
        ),
        "chart": "s8_physical_trend.png",
    },
]

# Limitations
limitations = [
    "Height/Weight missing for ~22% of rows, mostly in pre-1960 Games — physical trend charts exclude these.",
    "Medal counts include team sports where all teammates get a medal — de-duplication by (ID,Event,Year) is applied but individual vs team contribution is indistinguishable.",
    "Data ends at 2016 — post-COVID Games (Tokyo 2021, Paris 2024) are not included.",
    "noc_regions.csv has 3 unmatched NOCs → filled with Team name (minor impact).",
    "Art Competitions were part of the Olympics 1912–1948; athletes in those events skew physique columns.",
]

next_steps = [
    "Scrape or download Tokyo 2021 and Paris 2024 data to extend trends.",
    "Add GDP/population normalisation to compare countries fairly.",
    "Build a sport-specific medal prediction model using historical data.",
    "Investigate host-country advantage (stretch goal).",
    "Link to individual athlete career data to study longevity and peak age per sport.",
]

conclusion = {
    "plain_english": (
        "Over 120 years, Olympic athletes have become more diverse: women grew from 0% to 45% "
        "of participants, 230 countries now compete, and athletes peak ~2 years later (age 26 vs 24). "
        "The USA, Russia, and Germany dominate the medal table, while India's story is almost entirely "
        "field hockey — 173 of 197 medals from one sport, with a sharp post-1980 decline. "
        "Height is the strongest physical predictor of medals in Swimming, but effect sizes are modest; "
        "talent and training matter more than any single body measurement."
    ),
    "answer_to_project_question": (
        "Athlete bodies have changed modestly — slightly older and leaner, height unchanged. "
        "Women's participation has gone from zero to near-parity in 120 years. "
        "India has historically relied on field hockey for 88% of its medals; "
        "diversification into individual sports is recent and still limited."
    ),
    "single_most_important_factor": (
        "Women's participation growth: from 0% (1896) to 45% (2016) — "
        "the most dramatic structural change in Olympic history."
    ),
    "recommendations": [
        "For India's sports ministry: Invest in individual sports (Shooting, Wrestling, Athletics, Badminton) "
        "— each already shows early medal wins, and these scale better than team sports.",
        "For the IOC/national committees: Continue gender-parity policies; the data shows "
        "linear growth since 1976 — formal targets and sport-specific quotas accelerate the trend.",
    ],
}

output = {
    "insights":    insights,
    "limitations": limitations,
    "next_steps":  next_steps,
    "conclusion":  conclusion,
}

with open(os.path.join(OUT_DIR, "insights.json"), "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2, ensure_ascii=False)
print("insights.json saved.")

# Print for review
print("\n" + "=" * 70)
print("5 KEY INSIGHTS")
print("=" * 70)
for ins in insights:
    print(f"\n#{ins['rank']}  {ins['title']}")
    print(f"   Number  : {ins['number']}")
    print(f"   Detail  : {ins['detail'][:120]}...")
    print(f"   So what?: {ins['so_what'][:120]}...")

print("\n" + "=" * 70)
print("CONCLUSION")
print("=" * 70)
print(conclusion["answer_to_project_question"])
print("\nMost important factor:", conclusion["single_most_important_factor"])
print("\nRecommendations:")
for r in conclusion["recommendations"]:
    print(f"  - {r}")

print("\nSection 9 complete.")
