from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class RevenueImpact:
    """Carlyle Lever 1: ESG-driven top-line growth."""
    esg_premium_pct: float           # % uplift from sustainable product premium
    new_market_access_pct: float     # % revenue growth from ESG-gated markets
    retention_improvement_pct: float # % revenue retained from reduced churn
    total_uplift_usd: float          # Combined dollar impact, USD millions
    narrative: str = ""


@dataclass
class CostImpact:
    """Carlyle Lever 2: ESG-driven EBITDA margin improvement via cost reduction."""
    energy_savings_usd: float             # Energy efficiency savings
    waste_reduction_usd: float            # Waste/circular economy savings
    supply_chain_resilience_usd: float    # Avoided disruption costs
    turnover_reduction_usd: float         # Reduced hiring/training costs
    insurance_reduction_usd: float        # Lower insurance premiums
    total_savings_usd: float              # Combined dollar impact, USD millions
    narrative: str = ""


@dataclass
class FinancingImpact:
    """Carlyle Lever 3: ESG-driven financing cost advantages."""
    green_bond_discount_bps: float        # bps discount on green bonds / SLLs
    wacc_reduction_bps: float             # bps WACC reduction from lower risk premium
    credit_improvement_notches: float     # credit rating notch improvement
    annualized_savings_usd: float         # Annual financing cost saving, USD millions
    narrative: str = ""


@dataclass
class ResilienceValue:
    """Carlyle 2025 'Resilience: The Invisible Edge' — risk-adjusted value."""
    climate_risk_mitigation_usd: float       # NPV of avoided climate losses
    geopolitical_risk_reduction_usd: float   # Supply chain diversification value
    regulatory_tail_risk_usd: float          # Avoided fines/compliance costs
    resilience_premium_description: str = "" # Qualitative EBITDA-maintenance advantage
    narrative: str = ""

    @property
    def total_resilience_value_usd(self) -> float:
        return (self.climate_risk_mitigation_usd
                + self.geopolitical_risk_reduction_usd
                + self.regulatory_tail_risk_usd)


@dataclass
class CarlyleESGLens:
    """The full Carlyle EBITDA of ESG framework applied to a company."""
    revenue: RevenueImpact
    cost: CostImpact
    financing: FinancingImpact
    resilience: ResilienceValue
    total_ebitda_uplift_usd: float   # Revenue + Cost levers, USD millions
    total_ebitda_uplift_bps: float   # Margin improvement in basis points


@dataclass
class PLStatement:
    """P&L statement with baseline and ESG-adjusted view."""
    # Baseline
    revenue: float
    cogs: float
    gross_profit: float
    operating_expenses: float
    ebitda: float
    ebitda_margin_pct: float

    # ESG adjustments
    esg_revenue_uplift: float        # Lever 1 top-line addition
    esg_cost_savings: float          # Lever 2 cost reduction

    # ESG-adjusted outputs
    esg_adjusted_ebitda: float
    esg_ebitda_margin_pct: float
    esg_ebitda_delta_bps: float      # Margin improvement in basis points

    # Lever breakdown for display
    revenue_breakdown: dict = field(default_factory=dict)
    cost_breakdown: dict = field(default_factory=dict)


@dataclass
class BalanceSheet:
    """Balance sheet with baseline and ESG-adjusted view."""
    # Baseline
    total_assets: float
    total_debt: float
    total_equity: float

    # ESG asset adjustments
    green_capex_value: float              # Capitalized value of ESG investments
    carbon_credits_value: float           # Carbon credits on balance sheet

    # ESG liability adjustments
    esg_financing_savings_pv: float       # PV of financing cost reduction (5yr horizon)

    # ESG equity enhancements
    brand_resilience_premium: float       # ESG brand/moat value (qualitative)
    esg_adjusted_enterprise_value_delta: float  # Total EV enhancement from ESG

    # Adjusted totals
    esg_adjusted_assets: float
    esg_adjusted_equity: float
