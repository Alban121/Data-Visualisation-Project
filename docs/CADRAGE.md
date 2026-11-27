# Project framing: developer retention in French IT services companies (ESN)

> Framing agreed by the team in person on 2026-11-27. Figures computed on the raw Stack Overflow Developer Survey 2026
> (`survey_results_public.csv`), before any shared cleaning. They will be recomputed once the common core is in place.

## Subject

- **Theme:** Work
- **Sponsor:** Numeum (the professional association representing French IT services companies, "ESN")
- **Sponsor's question:** *"Do our ESN have a problem retaining their developers, and which levers should we act on?"*
- **Main dashboard message:** *"Among employed developers who answered the survey in France, those working in ESN are
  less satisfied than those in other sectors (53% satisfied vs 69%), and the gap widens with experience. In Western
  Europe, this gap does not appear."*

## Population used

- Respondents with `Employment == "Employed"` who answered `Industry`.
- **ESN** = `Industry == "IT services, consulting, systems integration, or managed services"`.
- **Western Europe** = Germany, Netherlands, Belgium, United Kingdom, Spain, Italy, Switzerland, Austria, Ireland,
  Portugal, Luxembourg (France excluded).

## Key figures

### Job satisfaction (`JobSat`, 0–10 scale)

| Population | Mean | % satisfied (score ≥ 7) | n |
|---|---|---|---|
| France, ESN | **6.1** | **53%** | 92 |
| France, other sectors | 7.0 | 69% | 468 |
| Western Europe, ESN | 6.85 | – | 734 |
| Western Europe, other sectors | 6.92 | – | 3,574 |

- Gap in France: **−0.9 point** (95% bootstrap CI: −1.4 to −0.4; Welch t-test p ≈ 0.001, Mann-Whitney p ≈ 0.002).
- No gap in Western Europe.

### Satisfaction in France by professional experience (`WorkExp`)

| Experience | Other sectors (n) | ESN (n) |
|---|---|---|
| 0–2 years | 6.7 (37) | 7.5 (4) |
| 3–5 years | 6.6 (74) | 6.1 (14) |
| 6–10 years | 6.9 (108) | 5.9 (23) |
| 11–20 years | 7.2 (154) | 5.8 (33) |
| 21+ years | 7.1 (93) | 6.4 (17) |

In Western Europe, both groups stay between 6.7 and 7.1 in every experience band.

### Median annual compensation (`ConvertedCompYearly`, USD)

| Experience | France, other (n) | France, ESN (n) | W. Europe, other (n) | W. Europe, ESN (n) |
|---|---|---|---|---|
| 0–2 years | 35,500 (23) | 43,500 (4) | 49,200 (167) | 45,900 (23) |
| 3–5 years | 45,500 (56) | 45,500 (13) | 60,300 (339) | 56,900 (64) |
| 6–10 years | 60,300 (97) | 51,400 (21) | 79,600 (662) | 73,300 (127) |
| 11–20 years | 72,200 (130) | 68,200 (29) | 95,900 (970) | 91,000 (217) |
| 21+ years | 89,300 (72) | 54,600 (15) | 96,700 (615) | 91,000 (139) |

- Values below 10,000 and above 400,000 USD excluded.
- In Western Europe, ESN are 5 to 8% below other sectors in every band.

### Other figures, France (ESN / other sectors)

- "Nothing has made my job easier in the past 6 months" (`JobEase`): 32% / 24%
- Fully remote (`WorkSetting`): 12% / 16% (Western Europe ESN: 31%)

## Candidate axes and ESN sample sizes

| # | Axis | Main columns | ESN n, France | ESN n, W. Europe |
|---|---|---|---|---|
| 1 | Satisfaction by experience | `JobSat`, `WorkExp` | 92 | 734 |
| 2 | What makes the job easier or harder | `JobEase`, `JobDifficulty` | 92 | 734 |
| 3 | Disengagement and its drivers | `JobSatComplacent` | 38 | 345 |
| 4 | Remote work and organisation | `WorkSetting`, `OrgSize` | 92 | 734 |
| 5 | Compensation and career | `ConvertedCompYearly`, `ICorPM` | 83 | 584 |
| 6 | AI, tools and tech budget | `AITry`, `AIAvoid`, `ToolCount`, `TechBudget` | ~76 | ~550 |

## Limits

- The survey shows gaps, not causes.
- It measures the satisfaction of current employees, not the attractiveness of ESN to candidates.
- Respondents are volunteers of an online survey: shares are shares of respondents, not of all developers.
- The ESN category is approximate: a consultant placed at a client may have answered the client's industry.

## Decisions still to make

- Final definition of "ESN" and of the Western Europe country list.
- Minimum sample size below which a figure is hidden or flagged.
- Satisfaction indicator: mean or % satisfied.
- Outlier filter for compensation.
- Owner of each axis and of the common core.
- Number of axes expected for a group of six (the brief plans five).
