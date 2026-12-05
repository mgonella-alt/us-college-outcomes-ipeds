# US College Admissions, Cost & Outcomes

*Education analytics · Public data (IPEDS)*

1,534 US colleges and universities from the federal IPEDS survey: how selective they are, what they cost, and whether students graduate.

**[Open the interactive dashboard](https://mgonella-alt.github.io/us-college-outcomes-ipeds/)** · [Findings deck (PDF)](deck/us-college-outcomes-ipeds-findings.pdf) · [PowerPoint](deck/us-college-outcomes-ipeds-findings.pptx)

![Dashboard screenshot](images/dashboard.png)

## At a glance

| Institutions | Median admit rate | Median 6-year grad rate | Median tuition 2013-14 |
|---|---|---|---|
| **1,534** | **67%** | **52%** | **$20,060** |

## Key findings

- More selective colleges graduate far more students: a median of 93% at colleges admitting under 25% vs 46% at those admitting 90%+ (admit rate vs grad rate r = -0.29).
- Median 2013-14 tuition was $27,726 at private not-for-profits vs $7,484 at publics (in-state sticker price).
- Tuition rose about 13% at both publics and privates between 2010-11 and 2013-14, roughly 4% a year.
- Most institutions are small: 63% enrol fewer than 5,000 students.
- Selectivity and graduation are correlated, not causal: selective colleges also enrol better-prepared, wealthier students.

## Data & method

- Normalised the 145 column names (collapsed repeated spaces); used the 'Variables' sheet as the data dictionary.
- Graduation rate = share of bachelor's students completing within 6 years (150% time).
- Medians used throughout because tuition and enrolment are skewed; missing values excluded per metric.
- Control filter compares public and private not-for-profit institutions.

**Source:** IPEDS_data.xlsx (NCES IPEDS Data Center)

## Dashboard features

- KPI cards, 5 charts and a **control filter** that recomputes everything
- Hover tooltips, a table view for every chart, light/dark mode
- Colour-blind-safe palette, no dual axes, values formatted for reading

## Repository contents

```
index.html                 interactive dashboard (self-contained, Chart.js)
data/                      raw data used
analysis/                  Python: cleaning, metrics and dashboard build
deck/                      findings deck (.pptx and .pdf)
images/dashboard.png       screenshot
```

## Reproduce

```bash
pip install -r analysis/requirements.txt
python analysis/build.py      # rebuilds index.html from data/
```

## Tools

Python (pandas, NumPy) · Chart.js · PowerPoint (native, editable charts) · GitHub Pages

---
Michael Gonella · Data Analytics Portfolio
