# Incentivising Nigeria's Agricultural Credit Guarantee Scheme Fund (ACGSF)

**Policy analysis · Data analysis · Monitoring & evaluation · Stakeholder coordination**

A policy options analysis on how to restore lender and farmer incentives under the Central Bank of Nigeria's Agricultural Credit Guarantee Scheme Fund. The scheme guarantees 75% of defaulted agricultural loans and pays farmers a 40% interest rebate for on-time repayment.

➡️ **Read the policy brief:** [`policy-brief/ACGSF_Incentive_Policy_Brief.md`](policy-brief/ACGSF_Incentive_Policy_Brief.md)

![ACGSF uptake trend](figures/01_uptake_trend.png)

## Background and my role

From 2011 to 2024, I worked in the **Development Finance Department of the Central Bank of Nigeria**, where the ACGSF is administered. On this work I:

- **Policy development:** prepared analysis and briefing material on incentive measures to make the scheme more attractive to lenders and farmers
- **Data analysis:** analyzed guaranteed loans by lender, purpose, state and repayment
- **Monitoring & evaluation:** tracked uptake, repayment and claims indicators
- **Stakeholder coordination:** worked with participating banks, state-level partners and farmer groups

The original working files were internal to the CBN and are not reproduced here. **This repository rebuilds the analysis from published CBN data only**, so every figure can be checked against a public source. The recommendations are my own professional analysis, not an official CBN position.

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | Uptake fell **60%** from its 2014 peak | 72,322 loans (2014) → 28,903 (2019) |
| 2 | Commercial banks effectively **exited** the scheme | 51% of loans (2012) → 4 loans (2019) |
| 3 | Claims settled are **tiny** relative to lending | ~0.15% of value guaranteed per year, 2017–2019 |
| 4 | The farmer rebate is **under-used** | 89 → 39–63 IDP claims per 100 repaid loans |
| 5 | Lending is **concentrated** | Food crops take 58–74% of loans; 3 states took 53% (Dec 2013) |

**Recommendation:** faster digital claims settlement, plus performance-based lender incentives, plus an automatic farmer rebate. Targeted reach should first be piloted in under-served states. The brief includes a full options matrix and an M&E framework.

## Repository structure

```
├── policy-brief/
│   └── ACGSF_Incentive_Policy_Brief.md   # Issue, findings, options, recommendation, M&E
├── data/
│   ├── raw/                              # Figures transcribed from CBN publications (source column on every row)
│   └── processed/
│       ├── acgsf_indicators.csv          # Derived policy indicators by year
│       ├── acgsf_powerbi_long.csv        # Tidy table ready for Power BI / Tableau
│       └── validation_report.txt         # Data consistency checks
├── figures/                              # Charts used in the brief
├── src/
│   └── analysis.py                       # Validation, indicators, charts
└── docs/
    └── SOURCES.md                        # Full source list and data notes
```

## Data quality checks

The script cross-checks the data against the CBN's own reported totals. All checks pass:

- Annual loans guaranteed reconcile **exactly** with the CBN's cumulative totals (2013 → 2015 → 2017 → 2019)
- Lender splits and purpose splits sum to the annual totals for every year with data
- Small differences between annual-report and statistical-bulletin values (2013–2015 revisions) are recorded, not hidden

## Reproduce

```bash
pip install -r requirements.txt
python src/analysis.py
```

## Skills demonstrated

Policy options analysis · Briefing for senior decision-makers · Incentive design · Monitoring & evaluation frameworks · Data validation · Python (pandas, matplotlib) · Power BI-ready data modelling · Stakeholder mapping

---

**Mfon Azebeokhai** · Dartmouth, Nova Scotia · mfonazebeokhai@gmail.com
