"""
ACGSF incentive analysis: reconstruction from public CBN data.

Run from the repository root:
    python src/analysis.py

Outputs:
    data/processed/acgsf_indicators.csv   - yearly policy indicators
    data/processed/acgsf_powerbi_long.csv - tidy long table for Power BI / Tableau
    data/processed/validation_report.txt  - data consistency checks
    figures/*.png                         - charts used in the policy brief
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
FIG = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

# Chart styling: one categorical order, thin marks, recessive grid
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
INK, INK_2, GRID = "#191919", "#666666", "#e5e5e5"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "axes.titlecolor": INK,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": INK_2, "ytick.color": INK_2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 150,
})
SOURCE_NOTE = "Source: Central Bank of Nigeria annual reports and statistical bulletin; analysis by Mfon Azebeokhai."


def load():
    annual = pd.read_csv(RAW / "acgsf_annual.csv")
    lender = pd.read_csv(RAW / "acgsf_by_lender.csv")
    purpose = pd.read_csv(RAW / "acgsf_by_purpose.csv")
    idp = pd.read_csv(RAW / "idp_claims.csv")
    cumulative = pd.read_csv(RAW / "acgsf_cumulative.csv")
    states = pd.read_csv(RAW / "acgsf_by_state_dec2013.csv")
    return annual, lender, purpose, idp, cumulative, states


def validate(annual, lender, purpose, cumulative):
    """Cross-check the annual series against the CBN's own cumulative totals."""
    lines = []
    cum = cumulative.set_index("as_at")
    ann = annual.set_index("year")
    for start, end, years in [("2013-12", "2015-12", [2014, 2015]),
                              ("2015-12", "2017-12", [2016, 2017]),
                              ("2017-12", "2019-12", [2018, 2019])]:
        expected = cum.loc[start, "loans_guaranteed_number"] + ann.loc[years, "loans_guaranteed_number"].sum()
        reported = cum.loc[end, "loans_guaranteed_number"]
        status = "PASS" if expected == reported else "CHECK"
        lines.append(f"[{status}] Cumulative loans {start} + annual {years} = {expected:,.0f}; reported {end} = {reported:,.0f}")

    for yr, grp in lender.groupby("year"):
        if len(grp) == 2 and yr in ann.index:
            total = grp["loans_number"].sum()
            reported = ann.loc[yr, "loans_guaranteed_number"]
            status = "PASS" if abs(total - reported) <= 1 else "CHECK"
            lines.append(f"[{status}] {yr} lender split sums to {total:,.0f}; annual total {reported:,.0f}")

    for yr, grp in purpose.groupby("year"):
        total = grp["loans_number"].sum()
        reported = ann.loc[yr, "loans_guaranteed_number"]
        status = "PASS" if abs(total - reported) <= 1 else "CHECK"
        lines.append(f"[{status}] {yr} purpose split sums to {total:,.0f}; annual total {reported:,.0f}")

    both = ann.dropna(subset=["loans_guaranteed_value_ngn_bn", "value_stat_bulletin_ngn_bn"])
    for yr, row in both.iterrows():
        gap = row["loans_guaranteed_value_ngn_bn"] - row["value_stat_bulletin_ngn_bn"]
        lines.append(f"[NOTE] {yr} value: annual report N{row['loans_guaranteed_value_ngn_bn']}bn vs "
                     f"statistical bulletin N{row['value_stat_bulletin_ngn_bn']}bn (gap {gap:+.2f}bn, revisions)")
    report = "\n".join(lines)
    (OUT / "validation_report.txt").write_text(report + "\n")
    print(report)


def indicators(annual, lender, idp):
    df = annual[["year", "loans_guaranteed_number", "loans_guaranteed_value_ngn_bn",
                 "loans_repaid_number", "loans_repaid_value_ngn_bn",
                 "claims_settled_number", "claims_settled_value_ngn_mn"]].copy()
    df["avg_loan_size_ngn"] = df["loans_guaranteed_value_ngn_bn"] * 1e9 / df["loans_guaranteed_number"]
    df["claims_to_guaranteed_value_pct"] = df["claims_settled_value_ngn_mn"] / (df["loans_guaranteed_value_ngn_bn"] * 1000) * 100

    cb = lender[lender["lender_type"] == "Commercial banks"][["year", "loans_number", "loans_value_ngn_bn"]]
    cb = cb.rename(columns={"loans_number": "cb_loans", "loans_value_ngn_bn": "cb_value_ngn_bn"})
    df = df.merge(cb, on="year", how="left")
    df["cb_share_of_loans_pct"] = df["cb_loans"] / df["loans_guaranteed_number"] * 100

    df = df.merge(idp, on="year", how="left").drop(columns=["source"])
    df["idp_claims_per_100_repaid"] = df["idp_claims_number"] / df["loans_repaid_number"] * 100
    df["avg_idp_rebate_ngn"] = df["idp_claims_value_ngn_mn"] * 1e6 / df["idp_claims_number"]
    df = df.round(2)
    df.to_csv(OUT / "acgsf_indicators.csv", index=False)
    return df


def powerbi_long(annual, lender, purpose, idp, states):
    rows = []
    for _, r in annual.iterrows():
        for col, metric, unit in [("loans_guaranteed_number", "Loans guaranteed", "count"),
                                  ("loans_guaranteed_value_ngn_bn", "Loans guaranteed", "NGN bn"),
                                  ("loans_repaid_number", "Loans repaid", "count"),
                                  ("loans_repaid_value_ngn_bn", "Loans repaid", "NGN bn"),
                                  ("claims_settled_number", "Default claims settled", "count"),
                                  ("claims_settled_value_ngn_mn", "Default claims settled", "NGN mn")]:
            if pd.notna(r[col]):
                rows.append(dict(year=r.year, dimension="Total", category="All", metric=metric, unit=unit, value=r[col]))
    for _, r in lender.iterrows():
        rows.append(dict(year=r.year, dimension="Lender", category=r.lender_type, metric="Loans guaranteed", unit="count", value=r.loans_number))
        rows.append(dict(year=r.year, dimension="Lender", category=r.lender_type, metric="Loans guaranteed", unit="NGN bn", value=r.loans_value_ngn_bn))
    for _, r in purpose.iterrows():
        rows.append(dict(year=r.year, dimension="Purpose", category=r.purpose, metric="Loans guaranteed", unit="count", value=r.loans_number))
        if pd.notna(r.loans_value_ngn_bn):
            rows.append(dict(year=r.year, dimension="Purpose", category=r.purpose, metric="Loans guaranteed", unit="NGN bn", value=r.loans_value_ngn_bn))
    for _, r in idp.iterrows():
        rows.append(dict(year=r.year, dimension="Total", category="All", metric="Interest drawback claims", unit="count", value=r.idp_claims_number))
        rows.append(dict(year=r.year, dimension="Total", category="All", metric="Interest drawback claims", unit="NGN mn", value=r.idp_claims_value_ngn_mn))
    for _, r in states.iterrows():
        rows.append(dict(year=2013, dimension="State (Dec 2013 only)", category=r.state, metric="Loans guaranteed", unit="count", value=r.loans_number))
    pd.DataFrame(rows).to_csv(OUT / "acgsf_powerbi_long.csv", index=False)


def finish(fig, name):
    fig.text(0.01, 0.01, SOURCE_NOTE, fontsize=7.5, color=INK_2)
    fig.savefig(FIG / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def charts(ind, purpose, states):
    # 1. Uptake: number and value as two panels (no dual axis)
    d = ind.dropna(subset=["loans_guaranteed_number"])
    d = d[d.year >= 2013]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].bar(d.year, d.loans_guaranteed_number / 1000, color=SERIES[0], width=0.6)
    axes[0].set_title("Loans guaranteed (thousands)")
    axes[0].set_ylim(0, 85)
    axes[1].plot(d.year, d.loans_guaranteed_value_ngn_bn, color=SERIES[0], linewidth=2, marker="o", markersize=5)
    axes[1].set_title("Value of loans guaranteed (NGN billion, nominal)")
    axes[1].set_ylim(0)
    for ax in axes:
        ax.set_xticks(d.year)
    peak = d.loc[d.loans_guaranteed_number.idxmax()]
    axes[0].annotate(f"Peak {peak.loans_guaranteed_number:,.0f} ({int(peak.year)})",
                     (peak.year, peak.loans_guaranteed_number / 1000), xytext=(0, 6),
                     textcoords="offset points", ha="center", fontsize=8.5, color=INK)
    fig.suptitle("ACGSF uptake fell by about 60% between 2014 and 2019", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    finish(fig, "01_uptake_trend.png")

    # 2. Commercial bank participation
    d = ind.dropna(subset=["cb_share_of_loans_pct"])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(d.year.astype(int).astype(str), d.cb_share_of_loans_pct, color=SERIES[0], width=0.55)
    for x, y, n in zip(d.year.astype(int).astype(str), d.cb_share_of_loans_pct, d.cb_loans):
        ax.annotate(f"{y:.1f}%\n({n:,.0f} loans)" if y >= 0.1 else f"<0.1%\n({n:,.0f} loans)", (x, y), xytext=(0, 4), textcoords="offset points",
                    ha="center", fontsize=8.5, color=INK)
    ax.set_ylim(0, 65)
    ax.set_ylabel("% of loans guaranteed")
    ax.set_title("Commercial banks almost stopped lending under the guarantee")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "02_commercial_bank_share.png")

    # 3. Interest drawback reach
    d = ind.dropna(subset=["idp_claims_per_100_repaid"])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(d.year.astype(int).astype(str), d.idp_claims_per_100_repaid, color=SERIES[0], width=0.55)
    for x, y in zip(d.year.astype(int).astype(str), d.idp_claims_per_100_repaid):
        ax.annotate(f"{y:.0f}", (x, y), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9, color=INK)
    ax.set_ylabel("IDP claims per 100 loans repaid")
    ax.set_ylim(0, 100)
    ax.set_title("Interest-rebate claims fell from 89 to 39–63 per 100 repaid loans")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "03_idp_reach.png")

    # 4. Purpose mix (100% stacked horizontal, fixed category order)
    order = ["Food crops", "Livestock", "Mixed farming", "Cash crops", "Fisheries", "Others"]
    p = purpose.pivot(index="year", columns="purpose", values="loans_number")[order]
    p = p.div(p.sum(axis=1), axis=0) * 100
    fig, ax = plt.subplots(figsize=(10, 3.6))
    left = pd.Series(0.0, index=p.index)
    labels = p.index.astype(str)
    for i, cat in enumerate(order):
        ax.barh(labels, p[cat], left=left, color=SERIES[i], height=0.6, label=cat,
                edgecolor="white", linewidth=2)
        for y, (l, w) in enumerate(zip(left, p[cat])):
            if w >= 7:
                ax.text(l + w / 2, y, f"{w:.0f}%", ha="center", va="center", fontsize=8.5, color="white")
        left += p[cat]
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of loans guaranteed")
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=6, loc="upper left", bbox_to_anchor=(0, -0.2), frameon=False, fontsize=8.5)
    ax.set_title("Food crops dominate; livestock, cash crops and fisheries stay small")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    finish(fig, "04_purpose_mix.png")

    # 5. Geographic concentration (December 2013 snapshot)
    s = states.sort_values("loans_number", ascending=False).head(10).iloc[::-1]
    zero = (states.loans_number == 0).sum()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(s.state, s.loans_number, color=SERIES[0], height=0.6)
    for y, v in zip(s.state, s.loans_number):
        ax.annotate(f"{v:,}", (v, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Loans guaranteed, December 2013")
    share = states.sort_values("loans_number", ascending=False).head(3).loans_number.sum() / states.loans_number.sum() * 100
    ax.set_title(f"December 2013: top 3 states took {share:.0f}% of loans; {zero} states had none")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "05_state_concentration_dec2013.png")


def main():
    annual, lender, purpose, idp, cumulative, states = load()
    validate(annual, lender, purpose, cumulative)
    ind = indicators(annual, lender, idp)
    powerbi_long(annual, lender, purpose, idp, states)
    charts(ind, purpose, states)
    cols = ["year", "loans_guaranteed_number", "avg_loan_size_ngn", "cb_share_of_loans_pct",
            "claims_to_guaranteed_value_pct", "idp_claims_per_100_repaid", "avg_idp_rebate_ngn"]
    print(ind[cols].to_string(index=False))


if __name__ == "__main__":
    main()
