# Sources and data notes

Every row in `data/raw/` has a `source` column. The publications used:

| Dataset | Source |
|---|---|
| Loans guaranteed, repaid and claims settled (2013–2019) | CBN *Annual Report* 2013, 2015, 2017 and 2019. Each report also gives the prior-year comparison: https://www.cbn.gov.ng |
| Value of loans guaranteed (2010–2016) | CBN *Statistical Bulletin* (2016), as tabulated in published research (Godfrey Okoye University eprint on agricultural subsidy and output) |
| Lender split (commercial vs microfinance banks) | CBN *Annual Report* 2013, 2015, 2017, 2019 |
| Purpose split | CBN *Annual Report* 2013, 2015, 2017, 2019 |
| Interest Drawback claims 2004–2010 | CBN Development Finance, *Interest Draw Back Claims* page: https://cbn.gov.ng/Devfin/IntrestDrawbackClaims.asp |
| Interest Drawback claims 2012–2019 | CBN *Annual Report* 2013, 2017, 2019 |
| Loans by state, December 2013 | CBN *ACGS Statistics, December 2013*: https://www.cbn.gov.ng/Out/2014/DFD/DECEMBER%202013%20ACGS%20STATISTICS.pdf |
| 2020 and 2021 totals; May 2022 cumulative | ACGSF Board and CBN statements reported by Vanguard (Mar 2021, Jun 2022), ThisDay (Mar 2021, Jul 2022) and BusinessDay (2022) |
| Scheme rules (75% cover, 40% IDP rebate) | CBN ACGSF page: https://www.cbn.gov.ng/DFD/agriculture/acgsf.html |

## Data notes

- **2012 loan count** is derived: the 2013 Annual Report gives 56,277 loans in 2013, "up 15.5%" on 2012, which implies about 48,725 loans.
- **2013 microfinance-bank figures** are derived as the total minus the commercial-bank figures.
- **2015 commercial-bank value** is printed as "N4.9 million" in the source. N4.9 billion is used, because that is the figure that reconciles with the N11.4 billion total.
- **Annual report vs statistical bulletin:** values for 2013–2015 differ by ₦0.14–0.54 bn because of revisions. The analysis uses annual-report values and keeps both columns.
- All naira values are **nominal**.
