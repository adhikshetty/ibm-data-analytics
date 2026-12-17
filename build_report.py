"""Build the HTML report from results.json"""
import json

with open(r"d:\projects\IBM\olympics_analysis\results.json") as f:
    d = json.load(f)

s = d["stats"]
charts = d["charts"]
athletes = d["top_athletes"]

# athlete table rows
rows = ""
for i, a in enumerate(athletes):
    rows += (
        f'<tr>'
        f'<td style="font-weight:600;color:#3b82d4;">{i+1}</td>'
        f'<td>{a["Name"]}</td>'
        f'<td>{a["Country"]}</td>'
        f'<td style="font-weight:700;">{a["Medals"]}</td>'
        f'</tr>\n'
    )

css = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;background:#f0f2f5;color:#1f2328;font-size:15px;line-height:1.6}
header{background:#1e3a5f;color:#fff;padding:32px 24px 24px;text-align:center}
header h1{font-size:2rem;font-weight:700;letter-spacing:-.5px}
header p{margin-top:6px;color:#a0c4ff;font-size:.95rem}
.container{max-width:1100px;margin:0 auto;padding:24px 16px 60px}
.section-title{font-size:1.15rem;font-weight:700;color:#1e3a5f;margin:36px 0 14px;padding-bottom:6px;border-bottom:2px solid #3b82d4}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;margin-bottom:8px}
.kpi{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:18px 14px;text-align:center}
.kpi .num{font-size:1.75rem;font-weight:800;color:#3b82d4}
.kpi .lbl{font-size:.8rem;color:#57606a;margin-top:4px;text-transform:uppercase;letter-spacing:.5px}
.clean-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-bottom:8px}
.clean-card{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:14px 16px}
.clean-card .title{font-size:.8rem;text-transform:uppercase;color:#57606a;letter-spacing:.5px;margin-bottom:8px}
.bar-wrap{background:#e5e7eb;border-radius:999px;height:8px;overflow:hidden}
.bar-fill{height:100%;border-radius:999px;background:#3b82d4}
.bar-label{display:flex;justify-content:space-between;font-size:.8rem;margin-top:4px;color:#57606a}
.chart-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.chart-box{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:16px}
.chart-box img{width:100%;height:auto;display:block}
.chart-box.full{grid-column:1/-1}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden;border:1px solid #e5e7eb}
thead{background:#1e3a5f;color:#fff}
th{padding:11px 14px;text-align:left;font-size:.85rem;text-transform:uppercase;letter-spacing:.4px}
td{padding:10px 14px;border-bottom:1px solid #f0f2f5;font-size:.93rem}
tr:last-child td{border-bottom:none}
tr:hover td{background:#f7f9ff}
@media(max-width:680px){.chart-grid{grid-template-columns:1fr}.chart-box.full{grid-column:1}}
footer{text-align:center;font-size:.75rem;color:#9ca3af;padding:24px 0 16px;border-top:1px solid #e5e7eb;margin-top:48px}
"""

removed = s["total_records"] - s["after_dedup"]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Olympic Games – Data Analysis Report</title>
<style>{css}</style>
</head>
<body>

<header>
  <h1>Olympic Games &#8211; Data Analysis Report</h1>
  <p>120 years of Olympic history &nbsp;|&nbsp; Athens 1896 &rarr; Rio 2016 &nbsp;|&nbsp; Powered by Python &amp; pandas</p>
</header>

<div class="container">

  <div class="section-title">Dataset Overview</div>
  <div class="kpi-grid">
    <div class="kpi"><div class="num">{s["total_records"]:,}</div><div class="lbl">Total Records</div></div>
    <div class="kpi"><div class="num">{s["unique_athletes"]:,}</div><div class="lbl">Unique Athletes</div></div>
    <div class="kpi"><div class="num">{s["unique_countries"]}</div><div class="lbl">Countries / NOCs</div></div>
    <div class="kpi"><div class="num">{s["unique_sports"]}</div><div class="lbl">Sports</div></div>
    <div class="kpi"><div class="num">{s["unique_events"]}</div><div class="lbl">Distinct Events</div></div>
    <div class="kpi"><div class="num">{s["total_medals"]:,}</div><div class="lbl">Total Medals</div></div>
    <div class="kpi"><div class="num">{s["year_range"][0]}&ndash;{s["year_range"][1]}</div><div class="lbl">Year Range</div></div>
    <div class="kpi"><div class="num">{s["avg_age"]}</div><div class="lbl">Avg Age (yrs)</div></div>
  </div>

  <div class="section-title">Data Quality &amp; Cleaning</div>
  <div class="clean-grid">
    <div class="clean-card">
      <div class="title">Records after de-duplication</div>
      <div style="font-size:1.4rem;font-weight:800;color:#22c55e">{s["after_dedup"]:,}</div>
      <div style="font-size:.82rem;color:#57606a">Removed {removed:,} duplicate athlete&#8209;event rows</div>
    </div>
    <div class="clean-card">
      <div class="title">Missing: Age ({s["pct_missing_age"]}%)</div>
      <div class="bar-wrap"><div class="bar-fill" style="width:{s["pct_missing_age"]}%;background:#f97316"></div></div>
      <div class="bar-label"><span>0%</span><span>100%</span></div>
    </div>
    <div class="clean-card">
      <div class="title">Missing: Height ({s["pct_missing_height"]}%)</div>
      <div class="bar-wrap"><div class="bar-fill" style="width:{s["pct_missing_height"]}%;background:#f97316"></div></div>
      <div class="bar-label"><span>0%</span><span>100%</span></div>
    </div>
    <div class="clean-card">
      <div class="title">Missing: Weight ({s["pct_missing_weight"]}%)</div>
      <div class="bar-wrap"><div class="bar-fill" style="width:{s["pct_missing_weight"]}%;background:#f97316"></div></div>
      <div class="bar-label"><span>0%</span><span>100%</span></div>
    </div>
    <div class="clean-card">
      <div class="title">Gender Split</div>
      <div class="bar-wrap"><div class="bar-fill" style="width:{s["pct_male"]}%;background:#3b82d4"></div></div>
      <div class="bar-label"><span>Male {s["pct_male"]}%</span><span>Female {s["pct_female"]}%</span></div>
    </div>
    <div class="clean-card">
      <div class="title">Athlete Physique Averages</div>
      <div style="font-size:.9rem;margin-top:4px">
        Height: <strong>{s["avg_height_cm"]} cm</strong><br>
        Weight: <strong>{s["avg_weight_kg"]} kg</strong>
      </div>
    </div>
  </div>

  <div class="section-title">Charts &amp; Visual Analysis</div>
  <div class="chart-grid">
    <div class="chart-box full">
      <img src="data:image/png;base64,{charts["participation_over_time"]}" alt="Participation over time">
    </div>
    <div class="chart-box full">
      <img src="data:image/png;base64,{charts["gender_over_time"]}" alt="Gender over time">
    </div>
    <div class="chart-box">
      <img src="data:image/png;base64,{charts["top_countries_medals"]}" alt="Top countries medals">
    </div>
    <div class="chart-box">
      <img src="data:image/png;base64,{charts["medal_breakdown"]}" alt="Medal breakdown">
    </div>
    <div class="chart-box">
      <img src="data:image/png;base64,{charts["age_distribution"]}" alt="Age distribution">
    </div>
    <div class="chart-box">
      <img src="data:image/png;base64,{charts["summer_vs_winter"]}" alt="Summer vs Winter">
    </div>
    <div class="chart-box full">
      <img src="data:image/png;base64,{charts["sports_by_events"]}" alt="Sports by events">
    </div>
    <div class="chart-box full">
      <img src="data:image/png;base64,{charts["height_vs_weight"]}" alt="Height vs Weight">
    </div>
  </div>

  <div class="section-title">All-Time Top 10 Athletes by Medal Count</div>
  <table>
    <thead>
      <tr><th>#</th><th>Athlete</th><th>Country</th><th>Total Medals</th></tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>

</div>

<footer>Made with IBM Bob</footer>
</body>
</html>"""

out_path = r"d:\projects\IBM\olympics_analysis\report.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"report.html written  ({len(html):,} chars)")
