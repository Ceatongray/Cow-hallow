"""
Web Search Tool
===============
Provides the agent with the ability to search for publicly available company
information: financials, ESG/sustainability reports, supply chain disclosures,
third-party ESG ratings, and industry benchmarks.

In production: plug in a real search API (Brave, Bing, Google Custom Search, etc.)
by setting the SEARCH_API_KEY and SEARCH_API_URL environment variables.
When those are absent, the tool returns a structured stub so the agent can
still exercise its reasoning with synthetic data.
"""
from __future__ import annotations

import json
import os

import httpx


SEARCH_API_URL = os.environ.get("SEARCH_API_URL", "")
SEARCH_API_KEY = os.environ.get("SEARCH_API_KEY", "")


def search_web(query: str, num_results: int = 5) -> str:
    """
    Search the web for ESG and financial information about a company.

    Args:
        query: Search query string (e.g. "Patagonia sustainability report 2023")
        num_results: Number of results to return (max 10)

    Returns:
        JSON string with search results including title, snippet, and URL.
    """
    if SEARCH_API_URL and SEARCH_API_KEY:
        return _live_search(query, num_results)
    else:
        return _stubbed_search(query)


def _live_search(query: str, num_results: int) -> str:
    """Call a real search API."""
    try:
        response = httpx.get(
            SEARCH_API_URL,
            params={"q": query, "count": num_results},
            headers={"Authorization": f"Bearer {SEARCH_API_KEY}"},
            timeout=10.0,
        )
        response.raise_for_status()
        data = response.json()
        results = []
        for item in data.get("results", data.get("webPages", {}).get("value", []))[:num_results]:
            results.append({
                "title": item.get("name", item.get("title", "")),
                "snippet": item.get("snippet", item.get("description", "")),
                "url": item.get("url", ""),
            })
        return json.dumps({"query": query, "results": results}, indent=2)
    except Exception as exc:
        return json.dumps({"query": query, "error": str(exc), "results": []})


def _stubbed_search(query: str) -> str:
    """
    Return structured stub results when no live search API is configured.

    The stub is query-aware: it returns context-relevant placeholder data
    that the agent can use to reason about the company's ESG profile.
    """
    q = query.lower()

    # Identify which type of information is being searched
    if any(kw in q for kw in ["sustainability", "esg report", "climate", "environmental"]):
        result_type = "esg_report"
    elif any(kw in q for kw in ["annual report", "10-k", "revenue", "ebitda", "financials"]):
        result_type = "financials"
    elif any(kw in q for kw in ["supply chain", "supplier", "sourcing", "procurement"]):
        result_type = "supply_chain"
    elif any(kw in q for kw in ["rating", "score", "msci", "sustainalytics", "cdp"]):
        result_type = "esg_rating"
    elif any(kw in q for kw in ["employee", "headcount", "workforce", "diversity", "turnover"]):
        result_type = "social"
    else:
        result_type = "general"

    stub_results = {
        "esg_report": [
            {
                "title": f"Sustainability Report — {query.split()[0].title()}",
                "snippet": (
                    "The company has committed to net-zero emissions by 2040, with interim "
                    "targets of 50% Scope 1 & 2 reduction by 2030. Renewable energy now "
                    "accounts for 45% of total electricity consumption. Waste diversion "
                    "rate reached 72% in the most recent reporting year. The company "
                    "publishes an annual TCFD-aligned climate report."
                ),
                "url": "https://example.com/sustainability-report",
            },
            {
                "title": "CDP Climate Response Rating",
                "snippet": (
                    "Achieved CDP Climate Score of B (Management level). Science-based "
                    "targets validated by SBTi. Carbon intensity reduced 18% vs. 2019 baseline."
                ),
                "url": "https://cdp.net/example",
            },
        ],
        "financials": [
            {
                "title": f"Annual Report — Financial Highlights",
                "snippet": (
                    "Revenue grew 8% year-over-year driven by premium product segments. "
                    "EBITDA margin of 18.5%. Operating cash flow conversion of 85%. "
                    "Capital allocation prioritises organic growth and selective M&A. "
                    "Debt/EBITDA of 2.1x. Interest coverage ratio 6.5x."
                ),
                "url": "https://example.com/annual-report",
            },
        ],
        "supply_chain": [
            {
                "title": "Supply Chain Transparency Report",
                "snippet": (
                    "Tier 1 supplier mapping complete across 95% of spend. 68% of strategic "
                    "suppliers have completed ESG self-assessments. Launched supply chain "
                    "decarbonisation programme with top 50 suppliers representing 80% of "
                    "Scope 3 emissions. No critical supply chain violations reported."
                ),
                "url": "https://example.com/supply-chain",
            },
        ],
        "esg_rating": [
            {
                "title": "MSCI ESG Rating: AA",
                "snippet": (
                    "Rated AA (Leader) by MSCI ESG Research. Strong governance structure, "
                    "transparent executive compensation, and robust board independence. "
                    "Environmental management systems certified to ISO 14001. "
                    "Sustainalytics ESG Risk Score: 18.4 (Low Risk)."
                ),
                "url": "https://msci.com/esg-ratings/example",
            },
        ],
        "social": [
            {
                "title": "Workforce & Inclusion Report",
                "snippet": (
                    "Annual employee turnover rate of 12% (vs. 18% industry average). "
                    "Employee engagement score 74/100. Living wage commitment across all "
                    "direct operations. Gender pay gap narrowed to 3.2%. Launched "
                    "apprenticeship programme targeting underserved communities."
                ),
                "url": "https://example.com/people-report",
            },
        ],
        "general": [
            {
                "title": f"Company Overview — ESG and Operations",
                "snippet": (
                    "Operations span 40+ countries with manufacturing concentrated in "
                    "Southeast Asia and distribution in North America and Europe. "
                    "The company has made ESG a strategic priority, integrating "
                    "sustainability KPIs into executive remuneration. "
                    "Board-level ESG committee established in 2021."
                ),
                "url": "https://example.com/about",
            },
        ],
    }

    results = stub_results.get(result_type, stub_results["general"])
    return json.dumps(
        {
            "query": query,
            "note": "No live search API configured — returning representative stub data for agent reasoning.",
            "results": results,
        },
        indent=2,
    )


# ─────────────────────────────────────────────
# Tool definition for Claude API
# ─────────────────────────────────────────────

TOOL_DEFINITION = {
    "name": "search_web",
    "description": (
        "Search the web for publicly available information about a company, including "
        "annual reports, ESG/sustainability reports, supply chain disclosures, "
        "third-party ESG ratings (MSCI, Sustainalytics, CDP), and industry benchmarks. "
        "Call this tool multiple times with different queries to build a comprehensive "
        "picture of the company's ESG profile and financial performance."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "The search query. Be specific: include the company name and the "
                    "type of information sought (e.g. 'Patagonia 2023 sustainability report', "
                    "'Microsoft ESG rating MSCI', 'Unilever supply chain emissions Scope 3')."
                ),
            },
            "num_results": {
                "type": "integer",
                "description": "Number of results to return (1-10, default 5).",
                "default": 5,
            },
        },
        "required": ["query"],
    },
}


def handle_tool_call(tool_input: dict) -> str:
    return search_web(
        query=tool_input["query"],
        num_results=tool_input.get("num_results", 5),
    )
