"""
Carlyle ESG Framework Constants and Scoring
============================================
Based on:
  - The Carlyle Group, "The EBITDA of ESG" (2023)
  - The Carlyle Group, "Resilience: The Invisible Edge" (2025)

The framework defines four financial levers through which ESG factors
translate into measurable economic value:

  Lever 1 — Revenue: ESG-driven top-line growth
  Lever 2 — Cost:    ESG-driven EBITDA margin improvement
  Lever 3 — Financing: ESG-linked capital cost advantages
  Lever 4 — Resilience: Risk-adjusted value of sustainable operations
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ImpactRange:
    """A quantification range with conservative, base, and optimistic estimates."""
    low: float    # Conservative case
    mid: float    # Base case
    high: float   # Optimistic case
    unit: str     # "pct_revenue", "pct_energy_cost", "bps", "pct_opex", etc.
    description: str = ""

    def apply(self, multiplier: float) -> float:
        """Apply an ESG confidence multiplier (0-1) to interpolate within the range."""
        multiplier = max(0.0, min(1.0, multiplier))
        # Interpolate: at multiplier=0.5, return mid; scale linearly toward high/low
        if multiplier >= 0.5:
            scale = (multiplier - 0.5) * 2  # 0→1 as multiplier goes 0.5→1
            return self.mid + scale * (self.high - self.mid)
        else:
            scale = multiplier * 2  # 0→1 as multiplier goes 0→0.5
            return self.low + scale * (self.mid - self.low)


# ─────────────────────────────────────────────
# LEVER 1: REVENUE IMPACTS
# ─────────────────────────────────────────────

REVENUE_ESG_PREMIUM = ImpactRange(
    low=0.01, mid=0.025, high=0.05,
    unit="pct_revenue",
    description="Premium pricing for sustainable/ESG-certified products and services. "
                "Consumers pay 5-12% more for certified sustainable goods; B2B contracts "
                "increasingly require supplier ESG compliance.",
)

REVENUE_NEW_MARKET_ACCESS = ImpactRange(
    low=0.005, mid=0.015, high=0.03,
    unit="pct_revenue",
    description="Access to ESG-gated markets: public sector contracts, sovereign wealth "
                "fund procurement, regulated financial products, and ESG-screened supply chains.",
)

REVENUE_CUSTOMER_RETENTION = ImpactRange(
    low=0.005, mid=0.01, high=0.02,
    unit="pct_revenue",
    description="Improved retention among ESG-aligned customers reduces churn. "
                "Purpose-driven brands report 20-30% higher customer loyalty indices.",
)

# ─────────────────────────────────────────────
# LEVER 2: COST / EBITDA IMPACTS
# ─────────────────────────────────────────────

COST_ENERGY_EFFICIENCY = ImpactRange(
    low=0.05, mid=0.10, high=0.15,
    unit="pct_energy_cost",
    description="Energy efficiency programs reduce utility bills. Renewables eliminate "
                "fossil fuel price volatility. Carlyle portfolio companies achieved "
                "average 10-12% energy cost reduction through structured programs.",
)

COST_WASTE_REDUCTION = ImpactRange(
    low=0.02, mid=0.05, high=0.08,
    unit="pct_waste_cost",
    description="Circular economy practices and waste reduction programs cut disposal "
                "costs. Remanufacturing and material recovery create secondary revenue.",
)

COST_SUPPLY_CHAIN_RESILIENCE = ImpactRange(
    low=0.05, mid=0.10, high=0.20,
    unit="pct_disruption_cost",
    description="Diversified, ESG-audited supply chains reduce disruption frequency "
                "and severity. Companies with resilient supply chains experienced "
                "40% lower disruption costs during COVID-19 and geopolitical shocks.",
)

COST_EMPLOYEE_TURNOVER = ImpactRange(
    low=0.10, mid=0.175, high=0.25,
    unit="pct_turnover_cost",
    description="Purpose-driven companies retain talent longer. Reducing annual turnover "
                "by 3-5 percentage points saves 50-200% of annual salary per retained "
                "employee (recruiting, onboarding, productivity ramp).",
)

COST_INSURANCE_REDUCTION = ImpactRange(
    low=0.03, mid=0.065, high=0.10,
    unit="pct_insurance_cost",
    description="Better ESG risk management lowers D&O, E&O, property, and "
                "environmental liability premiums. Insurers increasingly price "
                "climate and governance risk into coverage terms.",
)

# ─────────────────────────────────────────────
# LEVER 3: FINANCING IMPACTS
# ─────────────────────────────────────────────

FINANCING_GREEN_BOND_DISCOUNT = ImpactRange(
    low=15, mid=30, high=50,
    unit="bps",
    description="Green bonds and sustainability-linked loans (SLLs) price at a "
                "15-50bps discount vs. conventional debt (the 'greenium'). "
                "SLLs with ambitious KPIs have achieved up to 50bps margin ratchet.",
)

FINANCING_WACC_REDUCTION = ImpactRange(
    low=25, mid=50, high=75,
    unit="bps",
    description="Strong ESG profiles reduce perceived investment risk, lowering the "
                "equity risk premium. ESG leaders trade at lower beta and earn "
                "investor multiple expansion, reducing blended WACC.",
)

FINANCING_CREDIT_RATING_IMPROVEMENT = ImpactRange(
    low=0, mid=0.5, high=1.0,
    unit="notches",
    description="Rating agencies (Moody's, S&P, Fitch) increasingly integrate ESG "
                "into credit assessments. A one-notch upgrade reduces spreads by "
                "20-80bps depending on the rating tier.",
)

# ─────────────────────────────────────────────
# LEVER 4: RESILIENCE (2025 EXPANSION)
# ─────────────────────────────────────────────

RESILIENCE_CLIMATE_RISK_DISCOUNT = ImpactRange(
    low=0.005, mid=0.015, high=0.03,
    unit="pct_revenue",
    description="NPV of avoided physical and transition climate risks. Companies with "
                "climate adaptation plans face lower expected losses from extreme "
                "weather, regulatory carbon costs, and stranded assets.",
)

RESILIENCE_GEOPOLITICAL_SUPPLY = ImpactRange(
    low=0.005, mid=0.01, high=0.02,
    unit="pct_revenue",
    description="Geographically diversified, transparent supply chains reduce exposure "
                "to tariff shocks, trade disruptions, and forced labour regulations. "
                "Resilience: The Invisible Edge (2025) identifies this as the fastest- "
                "growing source of ESG alpha in volatile geopolitical environments.",
)

RESILIENCE_REGULATORY_TAIL_RISK = ImpactRange(
    low=0.002, mid=0.005, high=0.01,
    unit="pct_revenue",
    description="Proactive ESG compliance avoids growing regulatory fines (EU CSRD, "
                "SEC climate rules, CSDDD, TCFD). Early movers avoid retrofit costs "
                "and penalties that can represent 1-3% of annual revenue.",
)


# ─────────────────────────────────────────────
# INDUSTRY ADJUSTMENT MULTIPLIERS
# ─────────────────────────────────────────────

# Some industries have higher materiality for specific levers.
# Multiplier applied on top of the base ESG confidence multiplier.
INDUSTRY_ADJUSTMENTS: dict[str, dict[str, float]] = {
    "energy": {
        "cost": 1.4,         # Energy costs are dominant; efficiency gains are larger
        "resilience": 1.5,   # Climate transition risk is highest
        "financing": 1.3,    # Green bond market most developed
    },
    "consumer goods": {
        "revenue": 1.4,      # Highest ESG premium pricing opportunity
        "social": 1.3,       # Supply chain labour standards highly material
    },
    "manufacturing": {
        "cost": 1.3,
        "resilience": 1.2,
        "financing": 1.1,
    },
    "technology": {
        "governance": 1.3,   # Data privacy, ethics most material
        "social": 1.2,       # Talent market most sensitive
        "financing": 1.2,
    },
    "retail": {
        "revenue": 1.3,
        "supply_chain": 1.4,
    },
    "financial services": {
        "governance": 1.5,
        "financing": 1.4,
    },
    "healthcare": {
        "social": 1.4,
        "governance": 1.3,
    },
    "real estate": {
        "cost": 1.3,
        "financing": 1.5,    # Green building certifications most developed
    },
}


def get_industry_multiplier(industry: str, lever: str) -> float:
    """Return the industry adjustment multiplier for a given lever (default 1.0)."""
    industry_key = industry.lower()
    for key, adjustments in INDUSTRY_ADJUSTMENTS.items():
        if key in industry_key:
            return adjustments.get(lever, 1.0)
    return 1.0
