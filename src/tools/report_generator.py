"""
Financial Report Generator Tool
================================
Formats the Carlyle ESG financial impact analysis into a structured, readable
report covering:
  - ESG Factor Analysis (scores and findings by E/S/G dimension)
  - Carlyle ESG Lens (four levers with dollar impacts)
  - P&L Statement (baseline vs ESG-adjusted)
  - Balance Sheet (baseline vs ESG-adjusted)
  - Key Metrics Summary

Uses `rich` for terminal formatting when available; falls back to plain text.
"""
from __future__ import annotations

import json


def generate_financial_report(company_profile: dict, impacts: dict) -> str:
    """
    Format the ESG financial impact analysis as a structured report.

    Args:
        company_profile: Dict with company name, industry, and key financials
        impacts: Dict from calculate_financial_impact output

    Returns:
        Formatted report string (rich markup or plain text)
    """
    try:
        from rich.console import Console
        from rich.table import Table
        from rich.panel import Panel
        from rich.text import Text
        from rich import box
        import io

        output = io.StringIO()
        console = Console(file=output, width=100)
        _render_rich_report(console, company_profile, impacts, Table, Panel, Text, box)
        return output.getvalue()
    except ImportError:
        return _render_plain_report(company_profile, impacts)


def _render_rich_report(console, company_profile, impacts, Table, Panel, Text, box):
    from rich.rule import Rule

    company_name = impacts.get("company_name", company_profile.get("name", "Company"))
    industry = impacts.get("industry", company_profile.get("industry", ""))
    lens = impacts["carlyle_lens"]
    pl = impacts["pl_statement"]
    bs = impacts["balance_sheet"]

    # ─── Header ───────────────────────────────────
    console.print()
    console.print(Panel(
        f"[bold white]ESG FINANCIAL TRANSLATOR[/bold white]\n"
        f"[cyan]{company_name}[/cyan]  ·  {industry}\n"
        f"[dim]Carlyle EBITDA of ESG Framework  ·  Resilience: The Invisible Edge (2025)[/dim]",
        style="bold blue",
        width=100,
    ))

    # ─── Section 1: ESG Factor Summary ────────────
    console.print(Rule("[bold]SECTION 1 — ESG FACTOR ANALYSIS[/bold]"))
    esg_table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    esg_table.add_column("Dimension", style="bold")
    esg_table.add_column("Score", justify="center")
    esg_table.add_column("Rating")
    esg_table.add_column("Key Lever Mapping")

    e_score = company_profile.get("environmental_score", "—")
    s_score = company_profile.get("social_score", "—")
    g_score = company_profile.get("governance_score", "—")

    def _rating(score):
        if isinstance(score, (int, float)):
            if score >= 75: return "[green]Leader[/green]"
            if score >= 55: return "[yellow]Advanced[/yellow]"
            if score >= 35: return "[orange1]Developing[/orange1]"
            return "[red]Laggard[/red]"
        return "—"

    esg_table.add_row("Environmental (E)", str(e_score), _rating(e_score),
                       "Energy efficiency, waste reduction, climate risk")
    esg_table.add_row("Social (S)", str(s_score), _rating(s_score),
                       "Employee retention, supply chain, brand loyalty")
    esg_table.add_row("Governance (G)", str(g_score), _rating(g_score),
                       "Financing access, regulatory risk, ESG-linked debt")

    if company_profile.get("third_party_esg_rating"):
        esg_table.add_row("[dim]3rd Party Rating[/dim]",
                           company_profile["third_party_esg_rating"], "", "")

    console.print(esg_table)

    # ─── Section 2: Carlyle ESG Lens ──────────────
    console.print(Rule("[bold]SECTION 2 — CARLYLE ESG LENS: FOUR FINANCIAL LEVERS[/bold]"))
    lever_table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    lever_table.add_column("Lever", style="bold", width=28)
    lever_table.add_column("Impact ($M)", justify="right")
    lever_table.add_column("Key Driver")

    l1 = lens["lever_1_revenue"]
    l2 = lens["lever_2_cost"]
    l3 = lens["lever_3_financing"]
    l4 = lens["lever_4_resilience"]

    lever_table.add_row(
        "Lever 1 — Revenue",
        f"[green]+${l1['total_uplift_usd_m']:.1f}M[/green]",
        f"ESG premium {l1['esg_premium_pct']:.1f}% + market access {l1['new_market_access_pct']:.1f}%",
    )
    lever_table.add_row(
        "Lever 2 — Cost / EBITDA",
        f"[green]+${l2['total_savings_usd_m']:.1f}M[/green]",
        f"Energy ${l2['energy_savings_usd_m']:.1f}M · Turnover ${l2['turnover_reduction_usd_m']:.1f}M · SC ${l2['supply_chain_resilience_usd_m']:.1f}M",
    )
    lever_table.add_row(
        "Lever 3 — Financing",
        f"[green]+${l3['annualized_savings_usd_m']:.1f}M/yr[/green]",
        f"Green bond {l3['green_bond_discount_bps']:.0f}bps · WACC -{l3['wacc_reduction_bps']:.0f}bps",
    )
    lever_table.add_row(
        "Lever 4 — Resilience (2025)",
        f"[blue]${l4['total_resilience_value_usd_m']:.1f}M NPV[/blue]",
        "Climate · Geopolitical SC · Regulatory tail-risk",
    )
    lever_table.add_row(
        "[bold]TOTAL EBITDA UPLIFT[/bold]",
        f"[bold green]+${lens['total_ebitda_uplift_usd_m']:.1f}M[/bold green]",
        f"[bold]+{lens['total_ebitda_uplift_bps']:.0f} bps EBITDA margin improvement[/bold]",
    )
    console.print(lever_table)

    # Narratives
    console.print("[bold cyan]Revenue Lever:[/bold cyan]", l1["narrative"])
    console.print()
    console.print("[bold cyan]Cost Lever:[/bold cyan]", l2["narrative"])
    console.print()
    console.print("[bold cyan]Financing Lever:[/bold cyan]", l3["narrative"])
    console.print()
    console.print("[bold cyan]Resilience Lever:[/bold cyan]", l4["narrative"])
    console.print()

    # ─── Section 3: P&L Statement ────────────────
    console.print(Rule("[bold]SECTION 3 — P&L STATEMENT[/bold]"))
    pl_table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    pl_table.add_column("Line Item", style="bold", width=35)
    pl_table.add_column("Baseline ($M)", justify="right")
    pl_table.add_column("ESG Adjustment ($M)", justify="right")
    pl_table.add_column("ESG-Adjusted ($M)", justify="right")

    base = pl["baseline"]
    adj = pl["esg_adjustments"]
    adjusted = pl["esg_adjusted"]

    pl_table.add_row("Revenue",
                      f"${base['revenue_usd_m']:.1f}",
                      f"[green]+${adj['revenue_uplift_usd_m']:.1f}[/green]",
                      f"[bold]${adjusted['revenue_usd_m']:.1f}[/bold]")
    pl_table.add_row("Cost of Goods Sold",
                      f"(${base['cogs_usd_m']:.1f})", "—",
                      f"(${base['cogs_usd_m']:.1f})")
    pl_table.add_row("Gross Profit",
                      f"${base['gross_profit_usd_m']:.1f}", "—", "—")
    pl_table.add_row("Operating Expenses",
                      f"(${base['operating_expenses_usd_m']:.1f})",
                      f"[green]+${adj['cost_savings_usd_m']:.1f}[/green]", "—")
    pl_table.add_row(
        "[bold]EBITDA[/bold]",
        f"[bold]${base['ebitda_usd_m']:.1f}[/bold]",
        f"[bold green]+${adj['revenue_uplift_usd_m'] + adj['cost_savings_usd_m']:.1f}[/bold green]",
        f"[bold green]${adjusted['ebitda_usd_m']:.1f}[/bold green]",
    )
    pl_table.add_row(
        "[bold]EBITDA Margin[/bold]",
        f"[bold]{base['ebitda_margin_pct']:.1f}%[/bold]", "—",
        f"[bold green]{adjusted['ebitda_margin_pct']:.1f}% (+{adjusted['ebitda_delta_bps']:.0f}bps)[/bold green]",
    )
    console.print(pl_table)

    # Cost breakdown sub-table
    console.print("[bold]Cost Savings Breakdown:[/bold]")
    for item, value in adj["cost_breakdown"].items():
        console.print(f"  [green]•[/green] {item}: +${value:.2f}M")
    console.print()

    # ─── Section 4: Balance Sheet ──────────────────
    console.print(Rule("[bold]SECTION 4 — BALANCE SHEET[/bold]"))
    bs_table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold cyan")
    bs_table.add_column("Item", style="bold", width=40)
    bs_table.add_column("Baseline ($M)", justify="right")
    bs_table.add_column("ESG Adjustment ($M)", justify="right")
    bs_table.add_column("ESG-Adjusted ($M)", justify="right")

    base_bs = bs["baseline"]
    adj_bs = bs["esg_adjustments"]
    esg_bs = bs["esg_adjusted"]

    bs_table.add_row("Total Assets",
                      f"${base_bs['total_assets_usd_m']:.1f}",
                      f"[green]+${adj_bs['green_capex_value_usd_m'] + adj_bs['carbon_credits_value_usd_m']:.1f}[/green]",
                      f"[bold]${esg_bs['total_assets_usd_m']:.1f}[/bold]")
    bs_table.add_row("  → Green Capex / ESG Investments", "—",
                      f"+${adj_bs['green_capex_value_usd_m']:.1f}", "—")
    bs_table.add_row("  → Carbon Credits", "—",
                      f"+${adj_bs['carbon_credits_value_usd_m']:.1f}", "—")
    bs_table.add_row("Total Debt",
                      f"(${base_bs['total_debt_usd_m']:.1f})", "—",
                      f"(${base_bs['total_debt_usd_m']:.1f})")
    bs_table.add_row("  → PV of Financing Savings", "—",
                      f"[green]+${adj_bs['esg_financing_savings_pv_usd_m']:.1f}[/green]", "—")
    bs_table.add_row("Total Equity",
                      f"${base_bs['total_equity_usd_m']:.1f}",
                      f"[green]+${adj_bs['esg_adjusted_ev_delta_usd_m']:.1f}[/green]",
                      f"[bold green]${esg_bs['total_equity_usd_m']:.1f}[/bold green]")
    bs_table.add_row("  → EBITDA Uplift (capitalised)", "—",
                      f"+${adj_bs['esg_adjusted_ev_delta_usd_m'] - adj_bs['brand_resilience_premium_usd_m']:.1f}", "—")
    bs_table.add_row("  → Brand / Resilience Premium", "—",
                      f"+${adj_bs['brand_resilience_premium_usd_m']:.1f}", "—")
    console.print(bs_table)

    # ─── Section 5: Key Metrics ────────────────────
    console.print(Rule("[bold]SECTION 5 — KEY METRICS SUMMARY[/bold]"))
    metrics_table = Table(box=box.SIMPLE_HEAD, show_header=False)
    metrics_table.add_column("Metric", style="bold", width=45)
    metrics_table.add_column("Value", justify="right", style="bold green")

    metrics_table.add_row(
        "EBITDA Uplift (Revenue + Cost Levers)",
        f"+${lens['total_ebitda_uplift_usd_m']:.1f}M  (+{lens['total_ebitda_uplift_bps']:.0f}bps margin)",
    )
    metrics_table.add_row(
        "Financing Cost Savings (annualised)",
        f"+${l3['annualized_savings_usd_m']:.1f}M  ({l3['green_bond_discount_bps']:.0f}bps green bond discount)",
    )
    metrics_table.add_row(
        "WACC Reduction",
        f"-{l3['wacc_reduction_bps']:.0f}bps  → EV multiple expansion",
    )
    metrics_table.add_row(
        "Enterprise Value Enhancement (ESG)",
        f"+${adj_bs['esg_adjusted_ev_delta_usd_m']:.1f}M",
    )
    metrics_table.add_row(
        "Resilience Value (NPV, risk-adjusted)",
        f"${l4['total_resilience_value_usd_m']:.1f}M",
    )
    console.print(metrics_table)

    console.print()
    console.print(Panel(
        "[dim]Carlyle Group, 'The EBITDA of ESG' (2023) · 'Resilience: The Invisible Edge' (2025)\n"
        "This analysis applies publicly available ESG data and Carlyle framework ranges to "
        "quantify financial value. Figures represent estimated impacts and should be validated "
        "against company-specific data, audited financials, and sector benchmarks.[/dim]",
        title="[bold]Methodology Note[/bold]",
        style="dim",
    ))
    console.print()


def _render_plain_report(company_profile: dict, impacts: dict) -> str:
    """Plain-text fallback when rich is not installed."""
    company_name = impacts.get("company_name", company_profile.get("name", "Company"))
    industry = impacts.get("industry", company_profile.get("industry", ""))
    lens = impacts["carlyle_lens"]
    pl = impacts["pl_statement"]
    bs = impacts["balance_sheet"]

    lines = [
        "=" * 80,
        f"  ESG FINANCIAL TRANSLATOR — {company_name.upper()}",
        f"  Industry: {industry}",
        f"  Carlyle EBITDA of ESG Framework | Resilience: The Invisible Edge (2025)",
        "=" * 80,
        "",
        "SECTION 1 — ESG FACTOR ANALYSIS",
        "-" * 40,
        f"  Environmental Score : {company_profile.get('environmental_score', '—')}/100",
        f"  Social Score        : {company_profile.get('social_score', '—')}/100",
        f"  Governance Score    : {company_profile.get('governance_score', '—')}/100",
        f"  3rd Party Rating    : {company_profile.get('third_party_esg_rating', '—')}",
        "",
        "SECTION 2 — CARLYLE ESG LENS: FOUR FINANCIAL LEVERS",
        "-" * 40,
        f"  Lever 1 Revenue    : +${lens['lever_1_revenue']['total_uplift_usd_m']:.1f}M",
        f"  Lever 2 Cost       : +${lens['lever_2_cost']['total_savings_usd_m']:.1f}M",
        f"  Lever 3 Financing  : +${lens['lever_3_financing']['annualized_savings_usd_m']:.1f}M/yr  "
        f"({lens['lever_3_financing']['green_bond_discount_bps']:.0f}bps discount, "
        f"WACC -{lens['lever_3_financing']['wacc_reduction_bps']:.0f}bps)",
        f"  Lever 4 Resilience : ${lens['lever_4_resilience']['total_resilience_value_usd_m']:.1f}M NPV",
        f"  TOTAL EBITDA UPLIFT: +${lens['total_ebitda_uplift_usd_m']:.1f}M "
        f"(+{lens['total_ebitda_uplift_bps']:.0f}bps margin)",
        "",
        "SECTION 3 — P&L STATEMENT",
        "-" * 40,
        f"  {'Line Item':<35} {'Baseline':>12} {'ESG Adj':>12} {'Adjusted':>12}",
        f"  {'Revenue':<35} ${pl['baseline']['revenue_usd_m']:>10.1f}M "
        f"${pl['esg_adjustments']['revenue_uplift_usd_m']:>+10.1f}M "
        f"${pl['esg_adjusted']['revenue_usd_m']:>10.1f}M",
        f"  {'EBITDA':<35} ${pl['baseline']['ebitda_usd_m']:>10.1f}M "
        f"${pl['esg_adjustments']['revenue_uplift_usd_m'] + pl['esg_adjustments']['cost_savings_usd_m']:>+10.1f}M "
        f"${pl['esg_adjusted']['ebitda_usd_m']:>10.1f}M",
        f"  {'EBITDA Margin':<35} {pl['baseline']['ebitda_margin_pct']:>11.1f}% "
        f"{'':>12} {pl['esg_adjusted']['ebitda_margin_pct']:>10.1f}%"
        f" (+{pl['esg_adjusted']['ebitda_delta_bps']:.0f}bps)",
        "",
        "SECTION 4 — BALANCE SHEET",
        "-" * 40,
        f"  {'Total Assets':<40} ${bs['baseline']['total_assets_usd_m']:>10.1f}M  "
        f"→  ${bs['esg_adjusted']['total_assets_usd_m']:>10.1f}M",
        f"  {'Total Debt':<40} ${bs['baseline']['total_debt_usd_m']:>10.1f}M",
        f"  {'Total Equity':<40} ${bs['baseline']['total_equity_usd_m']:>10.1f}M  "
        f"→  ${bs['esg_adjusted']['total_equity_usd_m']:>10.1f}M",
        f"  {'ESG EV Enhancement':<40} +${bs['esg_adjustments']['esg_adjusted_ev_delta_usd_m']:>9.1f}M",
        "",
        "SECTION 5 — KEY METRICS SUMMARY",
        "-" * 40,
        f"  EBITDA Uplift       : +${lens['total_ebitda_uplift_usd_m']:.1f}M "
        f"(+{lens['total_ebitda_uplift_bps']:.0f}bps)",
        f"  Financing Savings   : +${lens['lever_3_financing']['annualized_savings_usd_m']:.1f}M/yr",
        f"  WACC Reduction      : -{lens['lever_3_financing']['wacc_reduction_bps']:.0f}bps",
        f"  EV Enhancement      : +${bs['esg_adjustments']['esg_adjusted_ev_delta_usd_m']:.1f}M",
        f"  Resilience Value    :  ${lens['lever_4_resilience']['total_resilience_value_usd_m']:.1f}M NPV",
        "",
        "=" * 80,
        "Carlyle Group, 'The EBITDA of ESG' (2023) | 'Resilience: The Invisible Edge' (2025)",
        "=" * 80,
    ]
    return "\n".join(lines)


# ─────────────────────────────────────────────
# Tool definition for Claude API
# ─────────────────────────────────────────────

TOOL_DEFINITION = {
    "name": "generate_financial_report",
    "description": (
        "Generate a structured, formatted ESG financial impact report covering: "
        "ESG Factor Analysis, Carlyle ESG Lens (four levers), P&L Statement "
        "(baseline vs ESG-adjusted), Balance Sheet (baseline vs ESG-adjusted), "
        "and Key Metrics Summary. Call this as the final step after "
        "calculate_financial_impact has produced impact data."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "company_profile": {
                "type": "object",
                "description": (
                    "Company profile including ESG scores from analyze_esg_factors. "
                    "Include: name, industry, revenue, and the ESG profile fields "
                    "(environmental_score, social_score, governance_score, third_party_esg_rating)."
                ),
            },
            "impacts": {
                "type": "object",
                "description": "Full output dict from calculate_financial_impact.",
            },
        },
        "required": ["company_profile", "impacts"],
    },
}


def handle_tool_call(tool_input: dict) -> str:
    return generate_financial_report(
        company_profile=tool_input["company_profile"],
        impacts=tool_input["impacts"],
    )
