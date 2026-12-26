"""Draw the comparison from the SQL minute counts, using a common baseline."""
import json
from pathlib import Path

data = json.loads(Path("data/results.json").read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" font-family="Arial,sans-serif" fill="#edf5ff">',
       '<rect width="960" height="360" rx="18" fill="#101a29"/>']

def label(x,y,s,size=16,color="#b2c3d9",weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')

label(36,40,"PULSE   /   JAIPUR SEMIFINALS",15,"#59e8c2",700)
label(724,40,"SYNTHETIC DATA   •   Q03",14)
label(36,83,"How many viewers stayed after minute 32?",30,"white",700)
label(36,112,"Audience remaining as a share of viewers present at minute 32",17)
for share in [100,75,50]:
    y=154+(100-share)*2.8
    label(36,y+5,f"{share}%")
    svg.append(f'<path d="M94 {y}H760" stroke="#304159"/>')
for j in range(4):
    label(80+220*j,332,f"{j+32}m")
for fixture,color in [("M03","#ff997f"),("M04","#58dfbf")]:
    counts=[r["ccv"] for r in data["03"] if r["fixture"]==fixture and 32<=r["m"]<=35]
    points=[(100+220*i,154+280*(1-n/counts[0])) for i,n in enumerate(counts)]
    path=" ".join(f"{x},{y:.1f}" for x,y in points)
    svg.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="4"/>')
    for x,y in points:
        svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}"/>')
    label(780,points[-1][1]+6,f"{fixture}   {counts[-1]/counts[0]:.2%}",20,color,700)
svg.append('</svg>')
Path("docs/retention.svg").write_text("\n".join(svg),encoding="utf8")
