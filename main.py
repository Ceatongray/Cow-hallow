#!/usr/bin/env python3
"""
ESG Financial Translator — CLI Entry Point
==========================================
Translates a company's supply chain, operations, and ESG data into P&L and
balance sheet impacts using the Carlyle EBITDA of ESG framework.

Usage:
    python main.py --company "Patagonia" --industry "retail/apparel"
    python main.py --company "Unilever" --industry "consumer goods"
    python main.py --company "Microsoft" --details "renewable energy 100%, carbon negative by 2030"
    python main.py --company "Tesla" --industry "automotive/energy" --verbose
    python main.py --company "Apple" --output json --industry "technology"

Environment:
    ANTHROPIC_API_KEY — required for Claude API access
    SEARCH_API_URL    — optional; live web search API endpoint
    SEARCH_API_KEY    — optional; live web search API key
"""
from __future__ import annotations

import argparse
import json
import os
import sys


def _check_api_key():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "Error: ANTHROPIC_API_KEY environment variable is not set.\n"
            "Set it with: export ANTHROPIC_API_KEY='your-key-here'\n"
            "Get a key at: https://console.anthropic.com/",
            file=sys.stderr,
        )
        sys.exit(1)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="esg-translator",
        description=(
            "ESG Financial Translator — Carlyle EBITDA of ESG Framework\n\n"
            "Converts a company's supply chain, operations, and social/environmental "
            "impact into P&L and balance sheet using publicly available information.\n\n"
            "Based on The Carlyle Group's 'The EBITDA of ESG' (2023) and "
            "'Resilience: The Invisible Edge' (2025)."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--company", "-c",
        required=True,
        help="Company name to analyse (e.g. 'Patagonia', 'Unilever', 'Tesla')",
    )
    parser.add_argument(
        "--industry", "-i",
        default="",
        help="Industry sector for context (e.g. 'retail/apparel', 'consumer goods', 'technology')",
    )
    parser.add_argument(
        "--details", "-d",
        default="",
        help=(
            "Optional freetext context about the company's supply chain, operations, "
            "or ESG practices (supplements web research)"
        ),
    )
    parser.add_argument(
        "--output", "-o",
        choices=["text", "json"],
        default="text",
        help="Output format: 'text' (default, formatted terminal report) or 'json' (raw impacts dict)",
    )
    parser.add_argument(
        "--model", "-m",
        default="claude-opus-4-6",
        help="Claude model to use (default: claude-opus-4-6)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print agent tool-call progress to stderr",
    )
    return parser.parse_args()


def main():
    args = _parse_args()
    _check_api_key()

    # Import after API key check to surface import errors cleanly
    from src.agent import ESGFinancialTranslator

    if args.verbose:
        print(f"\nESG Financial Translator", file=sys.stderr)
        print(f"Company  : {args.company}", file=sys.stderr)
        print(f"Industry : {args.industry or '(to be researched)'}", file=sys.stderr)
        print(f"Model    : {args.model}", file=sys.stderr)
        print(f"Output   : {args.output}", file=sys.stderr)
        print("-" * 50, file=sys.stderr)

    agent = ESGFinancialTranslator(model=args.model, verbose=args.verbose)

    try:
        result = agent.run(
            company_name=args.company,
            industry=args.industry,
            details=args.details,
        )
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user.", file=sys.stderr)
        sys.exit(0)
    except Exception as exc:
        print(f"\nError during analysis: {exc}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc(file=sys.stderr)
        sys.exit(1)

    print(result)


if __name__ == "__main__":
    main()
