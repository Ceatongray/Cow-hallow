from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class CompanyProfile:
    """Core financial profile for a company under ESG analysis."""
    name: str
    industry: str
    revenue: float            # USD millions
    cogs: float               # Cost of goods sold, USD millions
    operating_expenses: float # SG&A + R&D, USD millions
    ebitda: float             # Earnings before interest, taxes, depreciation, amortization
    total_assets: float       # USD millions
    total_debt: float         # USD millions
    equity: float             # Market or book equity, USD millions
    energy_costs: float       # Portion of COGS, USD millions
    headcount: int            # Full-time employees
    description: str = ""     # User-supplied operational/supply chain context

    @property
    def gross_profit(self) -> float:
        return self.revenue - self.cogs

    @property
    def ebitda_margin(self) -> float:
        return self.ebitda / self.revenue if self.revenue else 0.0

    @property
    def gross_margin(self) -> float:
        return self.gross_profit / self.revenue if self.revenue else 0.0

    @property
    def revenue_per_employee(self) -> float:
        return self.revenue / self.headcount * 1_000_000 if self.headcount else 0.0


@dataclass
class ESGProfile:
    """Structured ESG data derived from public research and user-supplied details."""
    environmental_score: float        # 0-100
    social_score: float               # 0-100
    governance_score: float           # 0-100
    supply_chain_notes: str = ""
    environmental_initiatives: list[str] = field(default_factory=list)
    social_programs: list[str] = field(default_factory=list)
    governance_practices: list[str] = field(default_factory=list)
    carbon_footprint_tco2e: float | None = None  # tonnes CO2 equivalent
    renewable_energy_pct: float | None = None    # % of energy from renewables
    employee_turnover_rate: float | None = None  # annual turnover %
    waste_diversion_rate: float | None = None    # % waste diverted from landfill
    supplier_esg_audit_pct: float | None = None  # % suppliers with ESG audits
    esg_linked_financing: bool = False           # has green bonds or SLLs
    third_party_esg_rating: str = ""             # e.g. "MSCI AA", "Sustainalytics Low Risk"

    @property
    def composite_score(self) -> float:
        """Weighted composite: E 40%, S 30%, G 30% — reflects Carlyle weighting."""
        return (self.environmental_score * 0.40
                + self.social_score * 0.30
                + self.governance_score * 0.30)

    @property
    def confidence_multiplier(self) -> float:
        """Maps composite score (0-100) to a 0.0–1.0 multiplier for impact ranges."""
        score = self.composite_score
        if score >= 80:
            return 1.0
        elif score >= 60:
            return 0.75
        elif score >= 40:
            return 0.50
        elif score >= 20:
            return 0.25
        return 0.10
