import json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

RAW = "data"; OUT = "figures"
EN = {'Politique, révolution et démocratie': 'Politics, revolution and democracy', 'Élections et instances indépendantes': 'Elections and independent bodies', 'Justice': 'Justice', 'Blocs et partis parlementaires': 'Parliamentary blocs and parties', 'Affaires étrangères et Palestine': 'Foreign affairs and Tunisians abroad', 'Banque centrale et finance': 'Central bank and finance', 'Fiscalité': 'Fiscal policy', 'Sécurité, défense et terrorisme': 'Security, defence and terrorism', 'Femmes, enfance et famille': 'Women, children and family', "Budget de l'État": 'State budget', 'Prêts et accords de financement': 'Loans and financing agreements', 'Collectivités locales': 'Local authorities', 'Éducation et enseignement supérieur': 'Education and higher education', 'Culture et tourisme': 'Culture and tourism', 'Énergie, industrie et mines': 'Energy, industry and mines', 'Eau potable': 'Drinking water', 'Agriculture et commerce': 'Agriculture and commerce', 'Affaires sociales et emploi': 'Social affairs and employment', 'Économie et investissement': 'Economy and investment', 'Transport': 'Transport', 'Jeunesse et sport': 'Youth and sport', "Foncier et domaines de l'État": 'Land and state property', 'Environnement et pollution': 'Environment and pollution', 'Santé': 'Health', 'Développement régional et infrastructures': 'Regional development and infrastructure'}
import os; os.makedirs(OUT, exist_ok=True)
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
C1, C2 = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})

year = pd.read_csv(f"{RAW}/share_by_year_40.csv", index_col=0)
year = year.rename(columns={"Affaires étrangères et Palestine": "Affaires étrangères et Tunisiens à l'étranger"})
leg = year.copy()

INST = ["Politique, révolution et démocratie", "Élections et instances indépendantes",
        "Blocs et partis parlementaires", "Justice"]
LOCAL = ["Développement régional et infrastructures", "Eau potable", "Transport", "Santé",
         "Foncier et domaines de l'État", "Environnement et pollution", "Jeunesse et sport"]
fam = pd.DataFrame({"inst": year[INST].sum(1), "local": year[LOCAL].sum(1)}).loc[2015:]

fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=200)
ax.axvspan(2021.6, 2022.9, color="#f3f3f3", lw=0)
ax.text(2022.25, fam.values.max() * 1.02, "no\nsittings", ha="center", va="top", color=INK2, fontsize=8.5)
for col, c, name in (("local", C2, "Public services and\nlocal development"), ("inst", C1, "Institutions and\npolitical life")):
    s = fam[col]
    for seg in (s.loc[:2021], s.loc[2023:]):
        ax.plot(seg.index, seg.values, color=c, lw=2, solid_capstyle="round")
        ax.scatter(seg.index, seg.values, s=36, color=c, edgecolor="white", linewidth=1.5, zorder=3)
    ax.text(2026.3, s.iloc[-1], f"{s.iloc[-1]:.0f}%  " + name, color=INK, va="center", fontsize=9.5)
    ax.text(2015, s.iloc[0] + (-2.2 if col == "local" else 1.4), f"{s.iloc[0]:.0f}%", ha="center", va="center", color=INK2, fontsize=9)
ax.set_xlim(2014.5, 2029.6); ax.set_ylim(0, fam.values.max() * 1.08)
ax.set_xticks(list(range(2015, 2027))); ax.set_xticklabels([str(y) if y != 2022 else "" for y in range(2015, 2027)])
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(AXIS); ax.tick_params(length=0)
ax.set_title("Institutional topics fell from 26% to 7% of debate; local services rose from 18% to 35%", loc="left", fontsize=12, color=INK, pad=22)
ax.text(0, 1.03, "Tunisian parliament, plenary sittings, 2015–2026. Share of words in speaker turns across the 25 substantive topics.",
        transform=ax.transAxes, color=INK2, fontsize=8.5)
fig.text(0.01, 0.01, "Institutions: politics and democracy, elections, blocs and parties, justice.  Local: regional development, water, transport,\n"
         "health, land, environment, youth and sport.\n"
         "Source: ARP deliberations archive, 722 sittings; 40-topic NMF model. 2026: January to 12 November (partial year).",
         color=INK2, fontsize=7.5)
fig.subplots_adjust(bottom=0.23, right=0.985, left=0.08, top=0.84)
fig.savefig(f"{OUT}/fig1_topic_families.png"); plt.close(fig)

L = pd.read_csv(f"{RAW}/share_by_leg_40.csv", index_col=0)
L = L.rename(index=EN)
L = L[["ARP 2014-2019", "ARP 2019-2024", "ANP 2023-2027"]]
L["delta"] = L["ANP 2023-2027"] - L["ARP 2014-2019"]
L = L.sort_values("delta")
vals = L[["ARP 2014-2019", "ARP 2019-2024", "ANP 2023-2027"]].values
cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(8.2, 9.2), dpi=200)
ax.imshow(vals, cmap=cmap, vmin=0, vmax=8, aspect="auto")
for i in range(vals.shape[0]):
    for j in range(3):
        v = vals[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8.5, color="#ffffff" if v > 5 else INK)
    d = L["delta"].iloc[i]
    ax.text(2.75, i, f"{d:+.1f}", ha="left", va="center", fontsize=8.5, color=INK2)
ax.set_xticks(range(3)); ax.set_xticklabels(["ARP I\n2014–2019", "ARP II\n2019–2021", "Assembly\n2023–"])
ax.xaxis.tick_top(); ax.set_yticks(range(len(L))); ax.set_yticklabels(L.index, fontsize=9)
ax.text(2.75, -0.95, "change,\nARP I →\n2023–", ha="left", va="bottom", fontsize=8, color=INK2)
ax.set_xticks(np.arange(-.5, 3, 1), minor=True); ax.set_yticks(np.arange(-.5, len(L), 1), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xlim(-0.5, 3.3)
fig.suptitle("Share of each topic in debate, by legislature (%)", x=0.02, ha="left", fontsize=12, color=INK)
fig.text(0.02, 0.945, "Topics sorted from the largest fall (top) to the largest rise (bottom). Source: ARP deliberations archive, 722 sittings.",
         color=INK2, fontsize=8.5)
fig.subplots_adjust(left=0.42, right=0.97, top=0.86, bottom=0.03)
fig.savefig(f"{OUT}/fig2_topics_by_legislature.png"); plt.close(fig)
print("ok")
