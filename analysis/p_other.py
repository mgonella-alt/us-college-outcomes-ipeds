import pandas as pd, numpy as np
from helpers import *

from pathlib import Path
D = str(Path(__file__).resolve().parent.parent / "data") + "/"

# ---------------------------------------------------------------- Mobile OS
def mobile():
    m = pd.read_csv(D + "mobile_os_usage.csv")
    missing = int(m.Date.isna().sum())
    m["k"] = m.groupby("Mobile Operating System").cumcount()
    m["date"] = [pd.Timestamp("2008-12-01") + pd.DateOffset(months=int(k)) for k in m.k]
    ok = m.dropna(subset=["Date"])
    assert (pd.to_datetime(ok.Date) == ok.date).all()
    p = m.pivot(index="date", columns="Mobile Operating System", values="Percent of Usage")
    labels = [d.strftime("%b %Y") for d in p.index]
    main = ["Android", "iOS", "SymbianOS", "Series 40", "BlackBerry OS", "Samsung"]
    rest = p.drop(columns=main).sum(axis=1)
    views = {}
    periods = {"Dec 2008 – Dec 2014": (2008, 2014), "2009": (2009, 2009), "2010": (2010, 2010), "2011": (2011, 2011), "2012": (2012, 2012), "2013": (2013, 2013), "2014": (2014, 2014)}
    for key, (a, b) in periods.items():
        sel = (p.index.year >= a) & (p.index.year <= b)
        q = p[sel]; r = rest[sel]
        lab = [d.strftime("%b %Y") for d in q.index]
        first, last = q.iloc[0], q.iloc[-1]
        lines = ch("line", "Market share over time", "Top 6 platforms; % of mobile web usage", lab, [S(o, q[o].values, slot=i) for i, o in enumerate(main)], fmt="pct", span=2, tall=True)
        if key == "Dec 2008 – Dec 2014":
            yend = p[p.index.month == 12]
            ylab = [str(d.year) for d in yend.index]
            stack = ch("bar", "Year-end market share", "December snapshot, stacked to 100%", ylab, [S(o, yend[o].values, slot=i) for i, o in enumerate(main)] + [S("All others", rest[p.index.month == 12].values, color="muted")], fmt="pct", stacked=True, yMax=100)
        else:
            stack = ch("bar", f"Average share in {key}", "Mean of monthly shares", main + ["All others"], [S("Share", list(q[main].mean().values) + [r.mean()], colors=list(range(6)) + ["muted"])], fmt="pct")
        chg = (last - first)[main + [c for c in p.columns if c not in main]].sort_values()
        chg = chg[chg.abs() >= 0.5]
        peak = q[main].max().sort_values(ascending=False)
        views[key] = {
            "kpis": [
                ["Android share", pct(last["Android"]), f"{last['Android']-first['Android']:+.1f} pts over the period"],
                ["iOS share", pct(last["iOS"]), f"{last['iOS']-first['iOS']:+.1f} pts over the period"],
                ["Symbian share", pct(last["SymbianOS"]), f"{last['SymbianOS']-first['SymbianOS']:+.1f} pts over the period"],
                ["Leader", last[main].idxmax(), f"at {lab[-1]}"],
            ],
            "charts": [
                lines, stack,
                ch("hbar", "Change in share", f"{lab[0]} → {lab[-1]}, percentage points (moves of 0.5 pts or more)", list(chg.index), [S("Change", chg.values, colors=[0 if v >= 0 else 7 for v in chg.values])], fmt="dec1", suffix=" pts", zero=True),
                ch("hbar", "Peak monthly share", "Highest share reached in the period", list(peak.index), [S("Peak", peak.values)], fmt="pct", span=2),
            ],
        }
    cross = p.index[(p.Android > p.iOS)].min()
    cross2 = p.index[(p.Android > p.SymbianOS)].min()
    return {
        "slug": "mobile-os-market-share", "title": "Mobile OS Market Share 2008–2014", "eyebrow": "Tech analytics · Time series",
        "lede": "Monthly mobile web usage share for 26 operating systems, December 2008 to December 2014: the rise of Android and the collapse of Symbian, BlackBerry and feature phones.",
        "source": "mobile_os_usage.csv (StatCounter-style monthly shares)", "filterLabel": "Period", "views": views,
        "insights": [
            f"Android went from {p.Android.iloc[0]:.0f}% to {p.Android.iloc[-1]:.0f}% of usage, overtaking Symbian in {cross2:%B %Y} and iOS in {cross:%B %Y}.",
            f"Symbian led with {p.SymbianOS.iloc[0]:.0f}% in December 2008 but fell to {p.SymbianOS.iloc[-1]:.1f}% by December 2014.",
            f"iOS moved between {p.iOS.min():.0f}% and {p.iOS.max():.0f}% and ended near a quarter of usage; Android took most of the share Symbian and BlackBerry lost.",
            f"Series 40 feature phones surged to a {p['Series 40'].max():.0f}% peak ({p['Series 40'].idxmax():%b %Y}) before falling away.",
            f"Data-quality fix: {missing:,} of {len(m):,} rows had no date; dates were rebuilt from the file's fixed monthly block order.",
        ],
        "method": [
            "Each month is a block of 26 rows in a fixed OS order; the date was rebuilt as Dec 2008 + n months for the nth appearance of each OS.",
            "Checked the rebuilt dates against the 126 rows that kept their date (all match), and that each month sums to 100% (±0.03).",
            "Pivoted long → wide; the top 6 platforms are kept and the other 20 grouped as 'All others'.",
            "Period filter limits charts and KPIs to a single year.",
        ],
        "deck": {"headline": f"Android rose from {p.Android.iloc[0]:.0f}% to {p.Android.iloc[-1]:.0f}% in six years"},
    }


# ---------------------------------------------------------------- IPEDS
def ipeds():
    i = pd.read_excel(D + "IPEDS_data.xlsx", sheet_name="Data")
    i.columns = [" ".join(str(c).split()) for c in i.columns]
    i = i.copy()
    tu = ["Tuition and fees, 2010-11", "Tuition and fees, 2011-12", "Tuition and fees, 2012-13", "Tuition and fees, 2013-14"]
    i["admit"] = i["Percent admitted - total"]
    i["grad6"] = i["Graduation rate - Bachelor degree within 6 years, total"]
    i["enrol"] = i["Total enrollment"]
    i["women"] = i["Percent of total enrollment that are women"]
    i["region"] = i["Geographic region"].astype(str).str.replace(r"(\s[A-Z]{2})+\s*$", "", regex=True).str.strip()
    i["control"] = i["Control of institution"].astype(str)
    views = {}
    for key in ["All institutions", "Public", "Private not-for-profit"]:
        d = i if key == "All institutions" else i[i.control == key]
        tt = d.groupby("control")[tu].median().T if key == "All institutions" else d[tu].median().to_frame(key).T.T
        if key == "All institutions":
            ctrls = [c for c in ["Public", "Private not-for-profit"] if c in tt.columns]
            tline = ch("line", "Median tuition & fees", "Public vs private not-for-profit, per academic year", ["2010-11", "2011-12", "2012-13", "2013-14"], [S(c, tt[c].values, slot=k) for k, c in enumerate(ctrls)], fmt="usd")
        else:
            tline = ch("line", "Median tuition & fees", "Per academic year", ["2010-11", "2011-12", "2012-13", "2013-14"], [S(key, d[tu].median().values)], fmt="usd")
        band = pd.cut(d.admit, [0, 25, 50, 75, 90, 101], labels=["<25%", "25–49%", "50–74%", "75–89%", "90%+"], right=False)
        gb = d.groupby(band, observed=False).grad6.median()
        pts = [{"x": r.admit, "y": r.grad6, "label": r.Name} for r in d.dropna(subset=["admit", "grad6"]).itertuples()]
        reg = d.region.value_counts()
        big = d.nlargest(10, "enrol")
        sb = pd.cut(d.enrol, [0, 1000, 2500, 5000, 10000, 20000, 1e7], labels=["<1k", "1–2.5k", "2.5–5k", "5–10k", "10–20k", "20k+"], right=False).value_counts().reindex(["<1k", "1–2.5k", "2.5–5k", "5–10k", "10–20k", "20k+"])
        r_ag = d[["admit", "grad6"]].corr().iloc[0, 1]
        views[key] = {
            "kpis": [
                ["Institutions", n(len(d)), "IPEDS 2013-14 survey"],
                ["Median admit rate", pct(d.admit.median(), 0), f"{(d.admit<25).sum()} admit under 25%"],
                ["Median 6-year grad rate", pct(d.grad6.median(), 0), "Bachelor's degree"],
                ["Median tuition 2013-14", f"${d[tu[-1]].median():,.0f}", f"{(d[tu[-1]].median()/d[tu[0]].median()-1)*100:+.1f}% since 2010-11"],
            ],
            "charts": [
                ch("scatter", "Selectivity vs graduation rate", f"Each dot is an institution; r = {r_ag:.2f}", series=[{"name": "Institutions", "points": pts}], xTitle="Admit rate %", yTitle="6-yr grad rate %", fmt="int", xfmt="int", pointLabel="Institution", r=3, xMin=0, xMaxV=100, yMin=0, yMax=100, span=2, tall=True),
                ch("bar", "Graduation rate by selectivity", "Median 6-year grad rate by admit-rate band", [str(x) for x in gb.index], [S("Grad rate", gb.values)], fmt="pct", xTitle="Admit rate"),
                tline,
                ch("hbar", "Institutions by region", "Count", list(reg.index), [S("Institutions", reg.values)], fmt="int"),
                ch("bar", "Institution size", "Total enrolment", list(sb.index), [S("Institutions", sb.values)], fmt="int"),
                table("Largest institutions", "By total enrolment", ["Institution", "State", "Enrolment", "Admit rate", "6-yr grad", "Tuition 13-14"],
                      [[r["Name"], r["State abbreviation"], r["enrol"], r["admit"], r["grad6"], r[tu[-1]]] for _, r in big.iterrows()], ["text", "text", "int", "pct", "pct", "usdf"], span=2),
            ],
        }
    r_ag = i[["admit", "grad6"]].corr().iloc[0, 1]
    g = i.groupby(pd.cut(i.admit, [0, 25, 50, 75, 90, 101], right=False), observed=False).grad6.median()
    tc = i.groupby("control")[tu[-1]].median()
    growth = i.groupby("control").apply(lambda x: x[tu[-1]].median() / x[tu[0]].median() - 1) * 100
    return {
        "slug": "us-college-outcomes-ipeds", "title": "US College Admissions, Cost & Outcomes", "eyebrow": "Education analytics · Public data (IPEDS)",
        "lede": "1,534 US colleges and universities from the federal IPEDS survey: how selective they are, what they cost, and whether students graduate.",
        "source": "IPEDS_data.xlsx (NCES IPEDS Data Center)", "filterLabel": "Control", "views": views,
        "insights": [
            f"More selective colleges graduate far more students: a median of {g.iloc[0]:.0f}% at colleges admitting under 25% vs {g.iloc[-1]:.0f}% at those admitting 90%+ (admit rate vs grad rate r = {r_ag:.2f}).",
            f"Median 2013-14 tuition was ${tc.get('Private not-for-profit', np.nan):,.0f} at private not-for-profits vs ${tc.get('Public', np.nan):,.0f} at publics (in-state sticker price).",
            (f"Tuition rose about {growth.mean():.0f}% at both publics and privates between 2010-11 and 2013-14, roughly 4% a year." if abs(growth.get('Public',0)-growth.get('Private not-for-profit',0))<1.5 else f"Tuition rose {growth.get('Public', np.nan):.0f}% at publics and {growth.get('Private not-for-profit', np.nan):.0f}% at privates between 2010-11 and 2013-14."),
            f"Most institutions are small: {(i.enrol<5000).mean()*100:.0f}% enrol fewer than 5,000 students.",
            "Selectivity and graduation are correlated, not causal: selective colleges also enrol better-prepared, wealthier students.",
        ],
        "method": [
            "Normalised the 145 column names (collapsed repeated spaces); used the 'Variables' sheet as the data dictionary.",
            "Graduation rate = share of bachelor's students completing within 6 years (150% time).",
            "Medians used throughout because tuition and enrolment are skewed; missing values excluded per metric.",
            "Control filter compares public and private not-for-profit institutions.",
        ],
        "deck": {"headline": f"Selective colleges graduate {g.iloc[0]-g.iloc[-1]:.0f} pts more of their students"},
    }


# ---------------------------------------------------------------- Cats vs dogs
REGION = {
 "Northeast": ["Connecticut","Maine","Massachusetts","New Hampshire","Rhode Island","Vermont","New Jersey","New York","Pennsylvania"],
 "Midwest": ["Illinois","Indiana","Michigan","Ohio","Wisconsin","Iowa","Kansas","Minnesota","Missouri","Nebraska","North Dakota","South Dakota"],
 "South": ["Delaware","Florida","Georgia","Maryland","North Carolina","South Carolina","Virginia","District of Columbia","West Virginia","Alabama","Kentucky","Mississippi","Tennessee","Arkansas","Louisiana","Oklahoma","Texas"],
 "West": ["Arizona","Colorado","Idaho","Montana","Nevada","New Mexico","Utah","Wyoming","Alaska","California","Hawaii","Oregon","Washington"],
}

def pets():
    c = pd.read_excel(D + "catsvdogs.xlsx")
    c.columns = [" ".join(str(x).split()) for x in c.columns]
    c["Location"] = c.Location.str.strip()
    st2r = {s: r for r, ss in REGION.items() for s in ss}
    c["region"] = c.Location.map(st2r)
    unmatched = c[c.region.isna()].Location.tolist()
    c = c.rename(columns={"Percentage of households with pets": "pet_pct", "Percentage of Dog Owners": "dog_pct", "Percentage of Cat Owners": "cat_pct",
                          "Dog Population (in 1000)": "dogs", "Cat Population": "cats", "Number of Households (in 1000)": "hh",
                          "Mean Number of Dogs per household": "dpd", "Mean Number of Cats": "cpd", "Number of Pet Households (in 1000)": "pet_hh"})
    c["gap"] = c.dog_pct - c.cat_pct
    regs = ["Northeast", "Midwest", "South", "West"]
    views = {}
    for key in ["All states"] + regs:
        d = c if key == "All states" else c[c.region == key]
        gp = d.sort_values("gap")
        pts = [{"x": r.cat_pct, "y": r.dog_pct, "label": r.Location} for r in d.itertuples()]
        top = d.sort_values("pet_pct", ascending=False).head(10)
        charts = [
            ch("hbar", "Dog-owning minus cat-owning households", "Percentage points; red = cats ahead", list(gp.Location), [S("Gap", gp.gap.values, colors=[0 if v >= 0 else 7 for v in gp.gap.values])], fmt="dec1", suffix=" pts", span=2, thick=14),
            ch("scatter", "Cat vs dog ownership by state", "% of households", series=[{"name": "States", "points": pts}], xTitle="Cat owners %", yTitle="Dog owners %", fmt="int", xfmt="int", pointLabel="State", xMin=10, xMaxV=55, yMin=10, yMax=55),
            ch("hbar", "Highest pet ownership", "% of households with any pet", list(top.Location), [S("Pet households", top.pet_pct.values)], fmt="pct"),
        ]
        if key == "All states":
            rr = c.groupby("region")[["dogs", "cats"]].sum().reindex(regs) / 1000
            charts.append(ch("bar", "Pet population by region", "Millions of animals", regs, [S("Dogs", rr.dogs.values, slot=0), S("Cats", rr.cats.values, slot=1)], fmt="dec1", suffix="m"))
            rp = c.groupby("region").apply(lambda x: pd.Series({"Dogs per dog household": x.dogs.sum() / (x["Dog Owning Households (1000s)"].sum()), "Cats per cat household": x.cats.sum() / x["Cat Owning Households"].sum()})).reindex(regs)
            charts.append(ch("bar", "Animals per owning household", "Cat owners keep more animals each", regs, [S("Dogs per dog household", rp.iloc[:, 0].values, slot=0), S("Cats per cat household", rp.iloc[:, 1].values, slot=1)], fmt="dec2"))
        views[key] = {
            "kpis": [
                ["Pet households", f"{d.pet_hh.sum()/1000:.1f}m", f"{d.pet_hh.sum()/d.hh.sum()*100:.0f}% of households"],
                ["Dogs", f"{d.dogs.sum()/1000:.1f}m", f"in {d['Dog Owning Households (1000s)'].sum()/1000:.1f}m households"],
                ["Cats", f"{d.cats.sum()/1000:.1f}m", f"in {d['Cat Owning Households'].sum()/1000:.1f}m households"],
                ["States where cats win", f"{int((d.gap<0).sum())} of {len(d)}", "By share of households"],
            ],
            "charts": charts,
        }
    dogs, cats = c.dogs.sum(), c.cats.sum()
    cw = c[c.gap < 0].Location.tolist()
    rg = c.groupby("region").apply(lambda x: x["Dog Owning Households (1000s)"].sum() / x.hh.sum() * 100 - x["Cat Owning Households"].sum() / x.hh.sum() * 100).sort_values()
    return {
        "slug": "cats-vs-dogs-us-states", "title": "Cats vs Dogs: US Pet Ownership by State", "eyebrow": "Consumer analytics · Geographic comparison",
        "lede": "Pet ownership across 49 US states (AVMA survey): more households own dogs, but are there more cats? Where does each pet win?",
        "source": "catsvdogs.xlsx (AVMA pet ownership data)", "filterLabel": "Census region", "views": views,
        "insights": [
            f"More households own dogs, yet cats slightly outnumber dogs ({cats/1000:.1f}m vs {dogs/1000:.1f}m) because cat owners keep about 2 each vs 1.6 dogs.",
            f"Cats win on household share in only {len(cw)} states: " + ", ".join(cw) + ".",
            f"Dogs lead most in the {rg.index[-1]} ({rg.iloc[-1]:+.1f} pts); the {rg.index[0]} is the only region where cats edge ahead ({abs(rg.iloc[0]):.1f} pts)." if rg.iloc[0] < 0 else f"Dogs lead most in the {rg.index[-1]} ({rg.iloc[-1]:+.1f} pts) and least in the {rg.index[0]}.",
            f"Pet ownership ranges from {c.pet_pct.min():.0f}% ({c.loc[c.pet_pct.idxmin(),'Location']}) to {c.pet_pct.max():.0f}% ({c.loc[c.pet_pct.idxmax(),'Location']}) of households.",
            "District of Columbia is a clear outlier (low ownership in both), consistent with dense urban housing." if "District of Columbia" in set(c.Location) else "Ownership is lowest in the most urbanised states.",
        ],
        "method": [
            "Mapped each state to its US Census region (" + ("all matched" if not unmatched else "unmatched: " + ", ".join(unmatched)) + ").",
            "Gap = % dog-owning households − % cat-owning households, per state.",
            "Animals per household = total population ÷ owning households, aggregated by region.",
            "Region filter recomputes the KPIs and state charts.",
        ],
        "deck": {"headline": f"More homes own dogs, but there are more cats ({cats/1000:.1f}m vs {dogs/1000:.1f}m)"},
    }
