"""
ESG Factor Analyzer Tool
========================
Parses raw research data gathered by web_search into a structured ESGProfile,
scoring E/S/G dimensions and mapping findings to the four Carlyle levers.
"""
from __future__ import annotations

import json
from src.models.company import ESGProfile


def analyze_esg_factors(company_name: str, raw_data: str) -> dict:
    """
    Parse gathered research into a structured ESG profile.

    This tool is called by the agent after collecting search results. The agent
    synthesises the research text into quantified scores and structured observations.
    The function validates the agent-supplied data and returns a serializable dict.

    Args:
        company_name: Name of the company being analysed
        raw_data: JSON string containing the agent's ESG analysis with scores
                  and initiative details derived from research

    Returns:
        Serialized ESGProfile as a dict, ready for use by calculate_financial_impact
    """
    try:
        data = json.loads(raw_data)
    except (json.JSONDecodeError, TypeError):
        # If agent passed a plain text analysis, extract what we can
        data = _parse_freetext_analysis(raw_data)

    # Build ESGProfile from structured data
    profile = ESGProfile(
        environmental_score=float(data.get("environmental_score", 50)),
        social_score=float(data.get("social_score", 50)),
        governance_score=float(data.get("governance_score", 50)),
        supply_chain_notes=data.get("supply_chain_notes", ""),
        environmental_initiatives=data.get("environmental_initiatives", []),
        social_programs=data.get("social_programs", []),
        governance_practices=data.get("governance_practices", []),
        carbon_footprint_tco2e=_opt_float(data.get("carbon_footprint_tco2e")),
        renewable_energy_pct=_opt_float(data.get("renewable_energy_pct")),
        employee_turnover_rate=_opt_float(data.get("employee_turnover_rate")),
        waste_diversion_rate=_opt_float(data.get("waste_diversion_rate")),
        supplier_esg_audit_pct=_opt_float(data.get("supplier_esg_audit_pct")),
        esg_linked_financing=bool(data.get("esg_linked_financing", False)),
        third_party_esg_rating=data.get("third_party_esg_rating", ""),
    )

    result = {
        "company_name": company_name,
        "environmental_score": profile.environmental_score,
        "social_score": profile.social_score,
        "governance_score": profile.governance_score,
        "composite_score": profile.composite_score,
        "confidence_multiplier": profile.confidence_multiplier,
        "supply_chain_notes": profile.supply_chain_notes,
        "environmental_initiatives": profile.environmental_initiatives,
        "social_programs": profile.social_programs,
        "governance_practices": profile.governance_practices,
        "carbon_footprint_tco2e": profile.carbon_footprint_tco2e,
        "renewable_energy_pct": profile.renewable_energy_pct,
        "employee_turnover_rate": profile.employee_turnover_rate,
        "waste_diversion_rate": profile.waste_diversion_rate,
        "supplier_esg_audit_pct": profile.supplier_esg_audit_pct,
        "esg_linked_financing": profile.esg_linked_financing,
        "third_party_esg_rating": profile.third_party_esg_rating,
        # Carlyle lever mapping narrative
        "lever_mapping": {
            "revenue": _revenue_mapping(profile),
            "cost": _cost_mapping(profile),
            "financing": _financing_mapping(profile),
            "resilience": _resilience_mapping(profile),
        },
    }
    return result


def _opt_float(value) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _parse_freetext_analysis(text: str) -> dict:
    """Fallback: extract basic signals from freetext if JSON parsing fails."""
    text_lower = text.lower()
    env_score = 60.0
    social_score = 55.0
    gov_score = 60.0

    # Simple keyword-based signal boosting
    if any(kw in text_lower for kw in ["net zero", "science-based", "renewable"]):
        env_score = 75.0
    if any(kw in text_lower for kw in ["living wage", "engagement", "diversity"]):
        social_score = 70.0
    if any(kw in text_lower for kw in ["board", "independent", "audit committee"]):
        gov_score = 72.0

    return {
        "environmental_score": env_score,
        "social_score": social_score,
        "governance_score": gov_score,
        "supply_chain_notes": text[:500] if text else "",
    }


def _revenue_mapping(esg: ESGProfile) -> str:
    levers = []
    if esg.renewable_energy_pct and esg.renewable_energy_pct >= 50:
        levers.append("renewable energy certification enables green product premium")
    if any("certif" in i.lower() for i in esg.environmental_initiatives):
        levers.append("product certifications unlock premium-price market segments")
    if esg.supplier_esg_audit_pct and esg.supplier_esg_audit_pct >= 60:
        levers.append("supply chain transparency enables B2G and ESG-screened procurement")
    if not levers:
        levers.append("ESG positioning creates modest premium pricing opportunity")
    return "; ".join(levers)


def _cost_mapping(esg: ESGProfile) -> str:
    levers = []
    if esg.renewable_energy_pct:
        levers.append(f"renewable energy ({esg.renewable_energy_pct:.0f}%) reduces utility costs and volatility")
    if esg.waste_diversion_rate:
        levers.append(f"waste diversion ({esg.waste_diversion_rate:.0f}%) cuts disposal costs")
    if esg.employee_turnover_rate and esg.employee_turnover_rate < 15:
        levers.append(f"below-average turnover ({esg.employee_turnover_rate:.0f}%) reduces recruitment costs")
    if esg.supplier_esg_audit_pct:
        levers.append("supply chain audits reduce disruption risk and associated costs")
    if not levers:
        levers.append("operational ESG improvements drive cost efficiencies across energy, waste, and talent")
    return "; ".join(levers)


def _financing_mapping(esg: ESGProfile) -> str:
    levers = []
    if esg.esg_linked_financing:
        levers.append("existing green bonds / SLLs demonstrate capital market ESG credibility")
    if esg.third_party_esg_rating and any(g in esg.third_party_esg_rating.upper() for g in ["AA", "A ", "LOW"]):
        levers.append(f"strong third-party rating ({esg.third_party_esg_rating}) supports lower risk premium")
    levers.append("ESG profile supports access to growing sustainable finance market at preferential rates")
    return "; ".join(levers)


def _resilience_mapping(esg: ESGProfile) -> str:
    levers = []
    if esg.carbon_footprint_tco2e:
        levers.append("measured carbon footprint indicates transition risk awareness")
    if esg.supplier_esg_audit_pct and esg.supplier_esg_audit_pct >= 60:
        levers.append("supply chain visibility reduces geopolitical and regulatory shock exposure")
    if any("tcfd" in i.lower() or "climate" in i.lower() for i in esg.environmental_initiatives):
        levers.append("TCFD-aligned climate risk management reduces physical and transition risk")
    if not levers:
        levers.append("building ESG resilience reduces tail-risk exposure to climate and regulatory disruptions")
    return "; ".join(levers)


# ─────────────────────────────────────────────
# Tool definition for Claude API
# ─────────────────────────────────────────────

TOOL_DEFINITION = {
    "name": "analyze_esg_factors",
    "description": (
        "Analyse and structure the ESG factors found in research into a scored profile "
        "mapped to the Carlyle EBITDA of ESG framework's four financial levers. "
        "Call this after gathering sufficient research via search_web. "
        "Provide ESG scores (0-100 per dimension) and any quantitative metrics found "
        "(renewable energy %, turnover rate, waste diversion, etc.) as a JSON object."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "company_name": {
                "type": "string",
                "description": "The company being analysed.",
            },
            "raw_data": {
                "type": "string",
                "description": (
                    "JSON string with the structured ESG analysis. Required fields: "
                    "environmental_score (0-100), social_score (0-100), governance_score (0-100). "
                    "Optional: supply_chain_notes, environmental_initiatives (array), "
                    "social_programs (array), governance_practices (array), "
                    "carbon_footprint_tco2e, renewable_energy_pct, employee_turnover_rate, "
                    "waste_diversion_rate, supplier_esg_audit_pct, esg_linked_financing (bool), "
                    "third_party_esg_rating (e.g. 'MSCI AA', 'Sustainalytics Low Risk 18.4')."
                ),
            },
        },
        "required": ["company_name", "raw_data"],
    },
}


def handle_tool_call(tool_input: dict) -> str:
    result = analyze_esg_factors(
        company_name=tool_input["company_name"],
        raw_data=tool_input["raw_data"],
    )
    return json.dumps(result, indent=2)
