"""
ESG Financial Translator Agent
================================
Main agent loop implementing the Carlyle EBITDA of ESG framework via Claude API
tool use. The agent researches a company using web search, analyses its ESG factors,
applies the Carlyle quantification methodology, and generates a structured P&L and
balance sheet report.
"""
from __future__ import annotations

import json
from typing import Any

import anthropic

from src.prompts.system_prompt import SYSTEM_PROMPT
from src.tools import web_search, esg_analyzer, financial_calculator, report_generator

# Model — use the most capable available for financial analysis quality
DEFAULT_MODEL = "claude-opus-4-6"

# Registered tools (definitions + handlers)
TOOLS: list[dict] = [
    web_search.TOOL_DEFINITION,
    esg_analyzer.TOOL_DEFINITION,
    financial_calculator.TOOL_DEFINITION,
    report_generator.TOOL_DEFINITION,
]

TOOL_HANDLERS: dict[str, Any] = {
    "search_web": web_search.handle_tool_call,
    "analyze_esg_factors": esg_analyzer.handle_tool_call,
    "calculate_financial_impact": financial_calculator.handle_tool_call,
    "generate_financial_report": report_generator.handle_tool_call,
}


class ESGFinancialTranslator:
    """
    Agentic ESG Financial Translator backed by Claude.

    The agent iterates through a tool-use loop:
    1. Send user message + system prompt
    2. Claude calls tools (search_web, analyze_esg_factors, etc.)
    3. Execute tools locally, return results to Claude
    4. Repeat until Claude returns end_turn with final report
    """

    def __init__(self, model: str = DEFAULT_MODEL, verbose: bool = False):
        self.client = anthropic.Anthropic()
        self.model = model
        self.verbose = verbose

    def run(self, company_name: str, industry: str = "", details: str = "") -> str:
        """
        Run the ESG financial analysis for a company.

        Args:
            company_name: Company to analyse (e.g. "Patagonia", "Unilever")
            industry: Optional industry context (e.g. "retail/apparel")
            details: Optional user-supplied supply chain / operations / ESG context

        Returns:
            Final formatted report string from the agent
        """
        user_message = self._build_user_message(company_name, industry, details)

        if self.verbose:
            print(f"\n[Agent] Starting ESG analysis for: {company_name}")
            print(f"[Agent] Industry: {industry or 'to be researched'}")
            if details:
                print(f"[Agent] Additional context: {details[:200]}...")

        messages = [{"role": "user", "content": user_message}]
        final_report = ""
        iterations = 0
        max_iterations = 20  # Safety limit

        while iterations < max_iterations:
            iterations += 1
            if self.verbose:
                print(f"\n[Agent] Sending to Claude (iteration {iterations})...")

            response = self.client.messages.create(
                model=self.model,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
                max_tokens=8192,
            )

            if self.verbose:
                print(f"[Agent] Stop reason: {response.stop_reason}")
                tool_calls = [b for b in response.content if b.type == "tool_use"]
                if tool_calls:
                    print(f"[Agent] Tool calls: {[t.name for t in tool_calls]}")

            # Append assistant response to message history
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                # Extract final text response
                final_report = _extract_text(response.content)
                break

            if response.stop_reason != "tool_use":
                # Unexpected stop reason
                final_report = _extract_text(response.content)
                break

            # Execute all tool calls in this response
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                tool_name = block.name
                tool_input = block.input

                if self.verbose:
                    print(f"[Tool] Calling {tool_name}...")

                handler = TOOL_HANDLERS.get(tool_name)
                if handler:
                    try:
                        result = handler(tool_input)
                    except Exception as exc:
                        result = json.dumps({"error": str(exc), "tool": tool_name})
                        if self.verbose:
                            print(f"[Tool] Error in {tool_name}: {exc}")
                else:
                    result = json.dumps({"error": f"Unknown tool: {tool_name}"})

                if self.verbose and tool_name == "generate_financial_report":
                    # Print the report as it's generated
                    print("\n" + "=" * 80)
                    print(result)
                    print("=" * 80 + "\n")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

            # Send tool results back to Claude
            messages.append({"role": "user", "content": tool_results})

        if not final_report and iterations >= max_iterations:
            final_report = "Analysis incomplete: maximum iteration limit reached."

        return final_report

    def _build_user_message(self, company_name: str, industry: str, details: str) -> str:
        parts = [f"Please perform a full ESG Financial Translation for **{company_name}**."]
        if industry:
            parts.append(f"Industry: {industry}.")
        if details:
            parts.append(f"\nAdditional context about the company's operations and supply chain:\n{details}")
        parts.append(
            "\nApply the Carlyle EBITDA of ESG framework across all four levers "
            "(Revenue, Cost, Financing, Resilience). Produce the complete P&L and "
            "balance sheet analysis with ESG-adjusted figures."
        )
        return " ".join(parts)


def _extract_text(content: list) -> str:
    """Extract text blocks from a Claude response content list."""
    texts = []
    for block in content:
        if hasattr(block, "type") and block.type == "text":
            texts.append(block.text)
        elif isinstance(block, dict) and block.get("type") == "text":
            texts.append(block.get("text", ""))
    return "\n".join(texts)
