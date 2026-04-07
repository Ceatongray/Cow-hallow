"""
Financial Impact Calculator Tool
=================================
Applies the Carlyle ESG framework quantification to produce P&L and balance sheet
impacts. Accepts the company profile and ESG profile as structured dicts from the
agent, delegates to the quantification module, and returns a serializable result.
"""
from __future__ import annotations

import json
from src.models.company import CompanyProfile, ESGProfile
from src.framework.quantification import (
    apply_carlyle_lens,
    build_pl_statement,
    build_balance_sheet,
)


def calculate_financial_impact(company_profile: dict, esg_profile: dict) -> dict:
    """
    Apply the Carlyle EBITDA of ESG framework to produce financial impact.

    Args:
        company_profile: Dict matching CompanyProfile fields
        esg_profile: Dict from analyze_esg_factors output

    Returns:
        Serializable dict containing CarlyleESGLens, PLStatement, and BalanceSheet data
    """
    co = _build_company_profile(company_profile)
    esg = _build_esg_profile(esg_profile)

    lens = apply_carlyle_lens(esg, co)
    pl = build_pl_statement(co, lens)
    bs = build_balance_sheet(co, lens)

    return {
        "company_name": co.name,
        "industry": co.industry,
        # Carlyle lens
        "carlyle_lens": {
            "lever_1_revenue": {
                "esg_premium_pct": round(lens.revenue.esg_premium_pct * 100, 2),
                "new_market_access_pct": round(lens.revenue.new_market_access_pct * 100, 2),
                "retention_improvement_pct": round(lens.revenue.retention_improvement_pct * 100, 2),
                "total_uplift_usd_m": round(lens.revenue.total_uplift_usd, 2),
                "narrative": lens.revenue.narrative,
            },
            "lever_2_cost": {
                "energy_savings_usd_m": round(lens.cost.energy_savings_usd, 2),
                "waste_reduction_usd_m": round(lens.cost.waste_reduction_usd, 2),
                "supply_chain_resilience_usd_m": round(lens.cost.supply_chain_resilience_usd, 2),
                "turnover_reduction_usd_m": round(lens.cost.turnover_reduction_usd, 2),
                "insurance_reduction_usd_m": round(lens.cost.insurance_reduction_usd, 2),
                "total_savings_usd_m": round(lens.cost.total_savings_usd, 2),
                "narrative": lens.cost.narrative,
            },
            "lever_3_financing": {
                "green_bond_discount_bps": round(lens.financing.green_bond_discount_bps, 1),
                "wacc_reduction_bps": round(lens.financing.wacc_reduction_bps, 1),
                "credit_improvement_notches": round(lens.financing.credit_improvement_notches, 2),
                "annualized_savings_usd_m": round(lens.financing.annualized_savings_usd, 2),
                "narrative": lens.financing.narrative,
            },
            "lever_4_resilience": {
                "climate_risk_mitigation_usd_m": round(lens.resilience.climate_risk_mitigation_usd, 2),
                "geopolitical_risk_reduction_usd_m": round(lens.resilience.geopolitical_risk_reduction_usd, 2),
                "regulatory_tail_risk_usd_m": round(lens.resilience.regulatory_tail_risk_usd, 2),
                "total_resilience_value_usd_m": round(lens.resilience.total_resilience_value_usd, 2),
                "resilience_premium_description": lens.resilience.resilience_premium_description,
                "narrative": lens.resilience.narrative,
            },
            "total_ebitda_uplift_usd_m": round(lens.total_ebitda_uplift_usd, 2),
            "total_ebitda_uplift_bps": round(lens.total_ebitda_uplift_bps, 0),
        },
        # P&L statement
        "pl_statement": {
            "baseline": {
                "revenue_usd_m": round(pl.revenue, 2),
                "cogs_usd_m": round(pl.cogs, 2),
                "gross_profit_usd_m": round(pl.gross_profit, 2),
                "operating_expenses_usd_m": round(pl.operating_expenses, 2),
                "ebitda_usd_m": round(pl.ebitda, 2),
                "ebitda_margin_pct": round(pl.ebitda_margin_pct, 1),
            },
            "esg_adjustments": {
                "revenue_uplift_usd_m": round(pl.esg_revenue_uplift, 2),
                "cost_savings_usd_m": round(pl.esg_cost_savings, 2),
                "revenue_breakdown": {k: round(v, 2) for k, v in pl.revenue_breakdown.items()},
                "cost_breakdown": {k: round(v, 2) for k, v in pl.cost_breakdown.items()},
            },
            "esg_adjusted": {
                "revenue_usd_m": round(pl.revenue + pl.esg_revenue_uplift, 2),
                "ebitda_usd_m": round(pl.esg_adjusted_ebitda, 2),
                "ebitda_margin_pct": round(pl.esg_ebitda_margin_pct, 1),
                "ebitda_delta_bps": round(pl.esg_ebitda_delta_bps, 0),
            },
        },
        # Balance sheet
        "balance_sheet": {
            "baseline": {
                "total_assets_usd_m": round(bs.total_assets, 2),
                "total_debt_usd_m": round(bs.total_debt, 2),
                "total_equity_usd_m": round(bs.total_equity, 2),
            },
            "esg_adjustments": {
                "green_capex_value_usd_m": round(bs.green_capex_value, 2),
                "carbon_credits_value_usd_m": round(bs.carbon_credits_value, 2),
                "esg_financing_savings_pv_usd_m": round(bs.esg_financing_savings_pv, 2),
                "brand_resilience_premium_usd_m": round(bs.brand_resilience_premium, 2),
                "esg_adjusted_ev_delta_usd_m": round(bs.esg_adjusted_enterprise_value_delta, 2),
            },
            "esg_adjusted": {
                "total_assets_usd_m": round(bs.esg_adjusted_assets, 2),
                "total_equity_usd_m": round(bs.esg_adjusted_equity, 2),
            },
        },
    }


def _build_company_profile(d: dict) -> CompanyProfile:
    return CompanyProfile(
        name=str(d.get("name", d.get("company_name", "Unknown"))),
        industry=str(d.get("industry", "General")),
        revenue=float(d.get("revenue", 1000)),
        cogs=float(d.get("cogs", d.get("revenue", 1000) * 0.55)),
        operating_expenses=float(d.get("operating_expenses", d.get("revenue", 1000) * 0.20)),
        ebitda=float(d.get("ebitda", d.get("revenue", 1000) * 0.18)),
        total_assets=float(d.get("total_assets", d.get("revenue", 1000) * 1.5)),
        total_debt=float(d.get("total_debt", d.get("revenue", 1000) * 0.4)),
        equity=float(d.get("equity", d.get("revenue", 1000) * 0.6)),
        energy_costs=float(d.get("energy_costs", d.get("revenue", 1000) * 0.04)),
        headcount=int(d.get("headcount", 5000)),
        description=str(d.get("description", "")),
    )


def _build_esg_profile(d: dict) -> ESGProfile:
    return ESGProfile(
        environmental_score=float(d.get("environmental_score", 50)),
        social_score=float(d.get("social_score", 50)),
        governance_score=float(d.get("governance_score", 50)),
        supply_chain_notes=str(d.get("supply_chain_notes", "")),
        environmental_initiatives=list(d.get("environmental_initiatives", [])),
        social_programs=list(d.get("social_programs", [])),
        governance_practices=list(d.get("governance_practices", [])),
        carbon_footprint_tco2e=_opt_float(d.get("carbon_footprint_tco2e")),
        renewable_energy_pct=_opt_float(d.get("renewable_energy_pct")),
        employee_turnover_rate=_opt_float(d.get("employee_turnover_rate")),
        waste_diversion_rate=_opt_float(d.get("waste_diversion_rate")),
        supplier_esg_audit_pct=_opt_float(d.get("supplier_esg_audit_pct")),
        esg_linked_financing=bool(d.get("esg_linked_financing", False)),
        third_party_esg_rating=str(d.get("third_party_esg_rating", "")),
    )


def _opt_float(value) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


# ─────────────────────────────────────────────
# Tool definition for Claude API
# ─────────────────────────────────────────────

TOOL_DEFINITION = {
    "name": "calculate_financial_impact",
    "description": (
        "Apply the Carlyle EBITDA of ESG framework to quantify the financial impact "
        "of a company's ESG profile. Produces P&L and balance sheet impacts across "
        "all four levers: Revenue, Cost, Financing, and Resilience. "
        "Call this after analyze_esg_factors has produced a structured ESG profile."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "company_profile": {
                "type": "object",
                "description": (
                    "Company financial profile. Fields: name (str), industry (str), "
                    "revenue (float, $M), cogs (float, $M), operating_expenses (float, $M), "
                    "ebitda (float, $M), total_assets (float, $M), total_debt (float, $M), "
                    "equity (float, $M), energy_costs (float, $M), headcount (int). "
                    "Omitted fields will be estimated from revenue using industry defaults."
                ),
                "properties": {
                    "name": {"type": "string"},
                    "industry": {"type": "string"},
                    "revenue": {"type": "number"},
                    "cogs": {"type": "number"},
                    "operating_expenses": {"type": "number"},
                    "ebitda": {"type": "number"},
                    "total_assets": {"type": "number"},
                    "total_debt": {"type": "number"},
                    "equity": {"type": "number"},
                    "energy_costs": {"type": "number"},
                    "headcount": {"type": "integer"},
                    "description": {"type": "string"},
                },
                "required": ["name", "industry", "revenue"],
            },
            "esg_profile": {
                "type": "object",
                "description": "ESG profile dict from analyze_esg_factors output.",
                "properties": {
                    "environmental_score": {"type": "number"},
                    "social_score": {"type": "number"},
                    "governance_score": {"type": "number"},
                    "supply_chain_notes": {"type": "string"},
                    "environmental_initiatives": {"type": "array", "items": {"type": "string"}},
                    "social_programs": {"type": "array", "items": {"type": "string"}},
                    "governance_practices": {"type": "array", "items": {"type": "string"}},
                    "carbon_footprint_tco2e": {"type": "number"},
                    "renewable_energy_pct": {"type": "number"},
                    "employee_turnover_rate": {"type": "number"},
                    "waste_diversion_rate": {"type": "number"},
                    "supplier_esg_audit_pct": {"type": "number"},
                    "esg_linked_financing": {"type": "boolean"},
                    "third_party_esg_rating": {"type": "string"},
                },
                "required": ["environmental_score", "social_score", "governance_score"],
            },
        },
        "required": ["company_profile", "esg_profile"],
    },
}


def handle_tool_call(tool_input: dict) -> str:
    result = calculate_financial_impact(
        company_profile=tool_input["company_profile"],
        esg_profile=tool_input["esg_profile"],
    )
    return json.dumps(result, indent=2)
