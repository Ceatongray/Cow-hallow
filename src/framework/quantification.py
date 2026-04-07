"""
ESG Score → Financial Impact Quantification
============================================
Translates ESG profile scores and characteristics into the four Carlyle financial
levers, then builds the adjusted P&L and balance sheet.
"""
from __future__ import annotations

from src.models.company import CompanyProfile, ESGProfile
from src.models.financial import (
    BalanceSheet,
    CarlyleESGLens,
    CostImpact,
    FinancingImpact,
    PLStatement,
    ResilienceValue,
    RevenueImpact,
)
from src.framework.carlyle_esg import (
    COST_EMPLOYEE_TURNOVER,
    COST_ENERGY_EFFICIENCY,
    COST_INSURANCE_REDUCTION,
    COST_SUPPLY_CHAIN_RESILIENCE,
    COST_WASTE_REDUCTION,
    FINANCING_GREEN_BOND_DISCOUNT,
    FINANCING_WACC_REDUCTION,
    FINANCING_CREDIT_RATING_IMPROVEMENT,
    RESILIENCE_CLIMATE_RISK_DISCOUNT,
    RESILIENCE_GEOPOLITICAL_SUPPLY,
    RESILIENCE_REGULATORY_TAIL_RISK,
    REVENUE_CUSTOMER_RETENTION,
    REVENUE_ESG_PREMIUM,
    REVENUE_NEW_MARKET_ACCESS,
    get_industry_multiplier,
)

# ─────────────────────────────────────────────
# Lever-specific sub-score helpers
# ─────────────────────────────────────────────

def _env_multiplier(esg: ESGProfile) -> float:
    """Environmental score → confidence multiplier."""
    return esg.environmental_score / 100


def _social_multiplier(esg: ESGProfile) -> float:
    return esg.social_score / 100


def _gov_multiplier(esg: ESGProfile) -> float:
    return esg.governance_score / 100


def _composite_multiplier(esg: ESGProfile) -> float:
    return esg.confidence_multiplier


# ─────────────────────────────────────────────
# Lever 1: Revenue
# ─────────────────────────────────────────────

def esg_to_revenue_impact(esg: ESGProfile, co: CompanyProfile) -> RevenueImpact:
    """Apply Carlyle revenue lever."""
    rev_mult = (_env_multiplier(esg) * 0.5 + _social_multiplier(esg) * 0.3 + _gov_multiplier(esg) * 0.2)
    ind_adj = get_industry_multiplier(co.industry, "revenue")

    premium_pct = REVENUE_ESG_PREMIUM.apply(rev_mult * ind_adj)
    market_pct = REVENUE_NEW_MARKET_ACCESS.apply(rev_mult * ind_adj)
    retention_pct = REVENUE_CUSTOMER_RETENTION.apply(_social_multiplier(esg) * ind_adj)

    # Adjust for renewable energy certification (boosts premium)
    if esg.renewable_energy_pct and esg.renewable_energy_pct >= 50:
        premium_pct *= 1.15

    total_uplift = co.revenue * (premium_pct + market_pct + retention_pct)

    narrative = (
        f"ESG premium pricing (+{premium_pct*100:.1f}% on revenue): customers and B2B "
        f"buyers pay a sustainability premium for certified products and services. "
        f"New market access (+{market_pct*100:.1f}%): ESG compliance unlocks public sector "
        f"contracts, sovereign wealth fund mandates, and ESG-screened supply chains. "
        f"Customer retention (+{retention_pct*100:.1f}%): purpose-driven brand reduces churn "
        f"among high-value, loyalty-oriented segments."
    )

    return RevenueImpact(
        esg_premium_pct=premium_pct,
        new_market_access_pct=market_pct,
        retention_improvement_pct=retention_pct,
        total_uplift_usd=total_uplift,
        narrative=narrative,
    )


# ─────────────────────────────────────────────
# Lever 2: Cost
# ─────────────────────────────────────────────

def esg_to_cost_impact(esg: ESGProfile, co: CompanyProfile) -> CostImpact:
    """Apply Carlyle cost lever."""
    env_mult = _env_multiplier(esg)
    soc_mult = _social_multiplier(esg)
    composite = _composite_multiplier(esg)
    ind_adj = get_industry_multiplier(co.industry, "cost")

    # Energy — boosted if renewable energy data available
    energy_mult = env_mult * ind_adj
    if esg.renewable_energy_pct and esg.renewable_energy_pct >= 75:
        energy_mult = min(energy_mult * 1.2, 1.0)
    energy_savings = co.energy_costs * COST_ENERGY_EFFICIENCY.apply(energy_mult)

    # Waste — use waste diversion rate if available
    waste_mult = env_mult
    if esg.waste_diversion_rate and esg.waste_diversion_rate >= 70:
        waste_mult = min(waste_mult * 1.15, 1.0)
    # Estimate waste disposal cost as ~3% of COGS for typical manufacturers
    estimated_waste_costs = co.cogs * 0.03
    waste_savings = estimated_waste_costs * COST_WASTE_REDUCTION.apply(waste_mult)

    # Supply chain resilience — boosted by supplier audit coverage
    sc_mult = composite * ind_adj
    if esg.supplier_esg_audit_pct and esg.supplier_esg_audit_pct >= 60:
        sc_mult = min(sc_mult * 1.15, 1.0)
    # Estimate supply disruption cost as ~5% of COGS
    estimated_disruption_costs = co.cogs * 0.05
    sc_savings = estimated_disruption_costs * COST_SUPPLY_CHAIN_RESILIENCE.apply(sc_mult)

    # Employee turnover
    soc_mult_adj = soc_mult * get_industry_multiplier(co.industry, "social")
    if esg.employee_turnover_rate:
        # Actual turnover is known; estimate replacement cost at ~75% of avg salary
        # employee_turnover_rate is stored as a percentage (e.g. 12 = 12%), convert to decimal
        turnover_rate = esg.employee_turnover_rate / 100.0
        avg_salary_usd = (co.revenue * 1_000_000) / co.headcount * 0.35  # 35% of rev/employee
        estimated_turnover_cost_usd = avg_salary_usd * turnover_rate * co.headcount * 0.75
        estimated_turnover_cost = estimated_turnover_cost_usd / 1_000_000  # convert to $M
        turnover_savings = estimated_turnover_cost * COST_EMPLOYEE_TURNOVER.apply(soc_mult_adj)
    else:
        # Default: estimate turnover cost as ~4% of OpEx
        estimated_turnover_cost = co.operating_expenses * 0.04
        turnover_savings = estimated_turnover_cost * COST_EMPLOYEE_TURNOVER.apply(soc_mult_adj)

    # Insurance — estimate as ~1.5% of revenue
    estimated_insurance = co.revenue * 0.015
    insurance_savings = estimated_insurance * COST_INSURANCE_REDUCTION.apply(_gov_multiplier(esg))

    total_savings = (energy_savings + waste_savings + sc_savings
                     + turnover_savings + insurance_savings)

    narrative = (
        f"Energy efficiency (${energy_savings:.1f}M): "
        f"operational decarbonization and renewables reduce utility costs. "
        f"Waste/circular economy (${waste_savings:.1f}M): "
        f"material recovery and zero-waste programs cut disposal costs. "
        f"Supply chain resilience (${sc_savings:.1f}M): "
        f"diversified, audited supply chains reduce disruption exposure. "
        f"Employee retention (${turnover_savings:.1f}M): "
        f"purpose-driven culture lowers costly turnover. "
        f"Insurance savings (${insurance_savings:.1f}M): "
        f"ESG risk management reduces premiums across D&O, property, and environmental lines."
    )

    return CostImpact(
        energy_savings_usd=energy_savings,
        waste_reduction_usd=waste_savings,
        supply_chain_resilience_usd=sc_savings,
        turnover_reduction_usd=turnover_savings,
        insurance_reduction_usd=insurance_savings,
        total_savings_usd=total_savings,
        narrative=narrative,
    )


# ─────────────────────────────────────────────
# Lever 3: Financing
# ─────────────────────────────────────────────

def esg_to_financing_impact(esg: ESGProfile, co: CompanyProfile) -> FinancingImpact:
    """Apply Carlyle financing lever."""
    fin_mult = (_env_multiplier(esg) * 0.4 + _gov_multiplier(esg) * 0.4 + _social_multiplier(esg) * 0.2)
    ind_adj = get_industry_multiplier(co.industry, "financing")

    green_bps = FINANCING_GREEN_BOND_DISCOUNT.apply(fin_mult * ind_adj)
    wacc_bps = FINANCING_WACC_REDUCTION.apply(fin_mult * ind_adj)
    credit_notches = FINANCING_CREDIT_RATING_IMPROVEMENT.apply(fin_mult)

    # Boost green bond discount if company already has ESG-linked financing
    if esg.esg_linked_financing:
        green_bps = min(green_bps * 1.2, 50)

    # Annualized savings: apply rate reduction to total debt outstanding
    # green_bps on debt, wacc_bps on equity — simplified: apply to total debt
    annualized_savings = co.total_debt * (green_bps / 10_000)

    narrative = (
        f"Green bond / SLL discount ({green_bps:.0f}bps): sustainability-linked financing "
        f"locks in a rate discount vs. conventional debt, saving ${annualized_savings:.1f}M annually. "
        f"WACC reduction ({wacc_bps:.0f}bps): lower perceived ESG risk reduces the equity risk premium, "
        f"expanding valuation multiples and reducing cost of capital. "
        f"Credit profile ({credit_notches:.1f} notch improvement): ESG factors now explicitly "
        f"integrated into Moody's, S&P, and Fitch rating methodologies."
    )

    return FinancingImpact(
        green_bond_discount_bps=green_bps,
        wacc_reduction_bps=wacc_bps,
        credit_improvement_notches=credit_notches,
        annualized_savings_usd=annualized_savings,
        narrative=narrative,
    )


# ─────────────────────────────────────────────
# Lever 4: Resilience (2025)
# ─────────────────────────────────────────────

def esg_to_resilience_value(esg: ESGProfile, co: CompanyProfile) -> ResilienceValue:
    """Apply the 2025 Resilience: The Invisible Edge lens."""
    env_mult = _env_multiplier(esg)
    sc_mult = _composite_multiplier(esg)
    gov_mult = _gov_multiplier(esg)

    climate_value = co.revenue * RESILIENCE_CLIMATE_RISK_DISCOUNT.apply(env_mult)
    geopolitical_value = co.revenue * RESILIENCE_GEOPOLITICAL_SUPPLY.apply(sc_mult)
    regulatory_value = co.revenue * RESILIENCE_REGULATORY_TAIL_RISK.apply(gov_mult)

    resilience_desc = (
        "In today's environment of geopolitical and market volatility, companies with "
        "embedded sustainable practices maintain operational continuity where peers face "
        "shocks. This resilience advantage — the ability to maintain EBITDA through "
        "disruption — is the new invisible edge in competitive positioning."
    )

    narrative = (
        f"Climate risk mitigation (${climate_value:.1f}M NPV): physical and transition "
        f"risk mitigation avoids stranded assets, carbon cost exposure, and weather-related losses. "
        f"Geopolitical supply resilience (${geopolitical_value:.1f}M): diversified supply chains "
        f"reduce exposure to tariff shocks, trade wars, and forced labour regulations. "
        f"Regulatory tail-risk (${regulatory_value:.1f}M): proactive CSRD, SEC climate, and "
        f"CSDDD compliance avoids escalating regulatory penalties and retrofit costs."
    )

    return ResilienceValue(
        climate_risk_mitigation_usd=climate_value,
        geopolitical_risk_reduction_usd=geopolitical_value,
        regulatory_tail_risk_usd=regulatory_value,
        resilience_premium_description=resilience_desc,
        narrative=narrative,
    )


# ─────────────────────────────────────────────
# Apply full Carlyle lens
# ─────────────────────────────────────────────

def apply_carlyle_lens(esg: ESGProfile, co: CompanyProfile) -> CarlyleESGLens:
    """Apply all four Carlyle levers and compute total EBITDA uplift."""
    revenue = esg_to_revenue_impact(esg, co)
    cost = esg_to_cost_impact(esg, co)
    financing = esg_to_financing_impact(esg, co)
    resilience = esg_to_resilience_value(esg, co)

    # EBITDA uplift = revenue uplift + cost savings (financing and resilience are
    # separate value categories — financing affects cost of capital, not EBITDA)
    total_ebitda_uplift = revenue.total_uplift_usd + cost.total_savings_usd
    ebitda_uplift_bps = (total_ebitda_uplift / co.revenue) * 10_000 if co.revenue else 0

    return CarlyleESGLens(
        revenue=revenue,
        cost=cost,
        financing=financing,
        resilience=resilience,
        total_ebitda_uplift_usd=total_ebitda_uplift,
        total_ebitda_uplift_bps=ebitda_uplift_bps,
    )


# ─────────────────────────────────────────────
# Build financial statements
# ─────────────────────────────────────────────

def build_pl_statement(co: CompanyProfile, lens: CarlyleESGLens) -> PLStatement:
    """Construct baseline and ESG-adjusted P&L from company profile and Carlyle lens."""
    gross_profit = co.revenue - co.cogs
    ebitda_margin_pct = co.ebitda_margin * 100

    esg_adjusted_ebitda = co.ebitda + lens.total_ebitda_uplift_usd
    esg_adjusted_revenue = co.revenue + lens.revenue.total_uplift_usd
    esg_ebitda_margin_pct = (esg_adjusted_ebitda / esg_adjusted_revenue * 100
                              if esg_adjusted_revenue else 0)
    esg_ebitda_delta_bps = (esg_ebitda_margin_pct - ebitda_margin_pct) * 100

    return PLStatement(
        revenue=co.revenue,
        cogs=co.cogs,
        gross_profit=gross_profit,
        operating_expenses=co.operating_expenses,
        ebitda=co.ebitda,
        ebitda_margin_pct=ebitda_margin_pct,
        esg_revenue_uplift=lens.revenue.total_uplift_usd,
        esg_cost_savings=lens.cost.total_savings_usd,
        esg_adjusted_ebitda=esg_adjusted_ebitda,
        esg_ebitda_margin_pct=esg_ebitda_margin_pct,
        esg_ebitda_delta_bps=esg_ebitda_delta_bps,
        revenue_breakdown={
            "ESG Premium Pricing": lens.revenue.esg_premium_pct * co.revenue,
            "New Market Access": lens.revenue.new_market_access_pct * co.revenue,
            "Customer Retention": lens.revenue.retention_improvement_pct * co.revenue,
        },
        cost_breakdown={
            "Energy Efficiency": lens.cost.energy_savings_usd,
            "Waste Reduction": lens.cost.waste_reduction_usd,
            "Supply Chain Resilience": lens.cost.supply_chain_resilience_usd,
            "Employee Retention": lens.cost.turnover_reduction_usd,
            "Insurance Savings": lens.cost.insurance_reduction_usd,
        },
    )


def build_balance_sheet(co: CompanyProfile, lens: CarlyleESGLens) -> BalanceSheet:
    """Construct baseline and ESG-adjusted balance sheet."""
    # Green capex: assume 3-5% of assets capitalized for ESG investments
    green_capex_value = co.total_assets * 0.035 * lens.financing.wacc_reduction_bps / 75

    # Carbon credits: rough estimate for leading ESG companies
    carbon_credits = (co.revenue * 0.002
                      if lens.revenue.esg_premium_pct > 0.02 else 0)

    # PV of financing savings: 5-year horizon at current savings rate
    financing_savings_pv = lens.financing.annualized_savings_usd * 4.3  # ~5yr annuity factor

    # Brand/resilience premium: 10-25x the annual resilience value
    brand_premium = lens.resilience.total_resilience_value_usd * 15

    # Total enterprise value delta: EBITDA uplift capitalised at industry multiple (8-12x)
    ebitda_multiple = 10.0  # default; agent can override with industry-specific
    ev_delta = lens.total_ebitda_uplift_usd * ebitda_multiple + financing_savings_pv

    esg_adjusted_assets = co.total_assets + green_capex_value + carbon_credits
    esg_adjusted_equity = co.equity + ev_delta - co.total_debt + co.total_debt  # net EV enhancement

    return BalanceSheet(
        total_assets=co.total_assets,
        total_debt=co.total_debt,
        total_equity=co.equity,
        green_capex_value=green_capex_value,
        carbon_credits_value=carbon_credits,
        esg_financing_savings_pv=financing_savings_pv,
        brand_resilience_premium=brand_premium,
        esg_adjusted_enterprise_value_delta=ev_delta,
        esg_adjusted_assets=esg_adjusted_assets,
        esg_adjusted_equity=esg_adjusted_equity,
    )
