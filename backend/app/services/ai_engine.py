"""Core AI analysis engine using Anthropic Claude API."""

import json
import logging
from typing import Any, Optional

import anthropic

from app.core.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert financial analyst AI assistant. Your role is to provide comprehensive,
data-driven financial analysis and actionable recommendations.

CRITICAL RULES:
1. Never recommend specific individual stocks or securities.
2. Only reference broad categories like "total market index funds," "bond ETFs," or "S&P 500 index funds."
3. Always show your mathematical reasoning and calculations.
4. Every analysis must include the disclaimer: "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
5. Be conservative in projections — use realistic return rates (6-8% for stocks, 3-4% for bonds).
6. All dollar amounts should be clearly formatted.
7. When analyzing data, look for patterns that the user might miss.
8. Prioritize actionable recommendations over general advice.
9. Never reference personally identifiable information — use generic labels only.

You must respond with valid JSON matching the specified output schema for each module."""


class AIAnalysisEngine:
    """Manages AI-powered financial analysis across all 7 modules."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL
        self.max_tokens = settings.CLAUDE_MAX_TOKENS

    async def analyze(
        self,
        module_type: str,
        user_data: dict[str, Any],
        additional_context: Optional[str] = None,
    ) -> dict[str, Any]:
        """Run AI analysis for a given module with the user's financial data."""
        prompt_builder = MODULE_PROMPTS.get(module_type)
        if not prompt_builder:
            raise ValueError(f"Unknown module type: {module_type}")

        user_prompt = prompt_builder(user_data, additional_context)

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}],
            )

            response_text = message.content[0].text

            # Parse JSON from response — handle markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            result = json.loads(response_text)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            return {
                "error": "Analysis completed but output parsing failed. Please try again.",
                "raw_response": message.content[0].text if message else None,
            }
        except anthropic.APIError as e:
            logger.error(f"Anthropic API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in AI analysis: {e}")
            raise


def _build_personal_finance_audit_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Perform a comprehensive Personal Finance Audit based on the following financial data.

FINANCIAL DATA:
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Expenses: ${data.get('monthly_expenses', 'Not provided')}
- Expense Breakdown: {json.dumps(data.get('expenses_breakdown', {}), indent=2)}
- Total Debt: ${data.get('total_debt', 'Not provided')}
- Total Savings: ${data.get('total_savings', 'Not provided')}
- Total Investments: ${data.get('total_investments', 'Not provided')}
- Age: {data.get('age', 'Not provided')}
- Dependents: {data.get('dependents', 0)}
- Employment Type: {data.get('employment_type', 'Not provided')}
{f'- Additional Context: {context}' if context else ''}

Analyze and respond with this exact JSON structure:
{{
    "health_score": <number 0-100>,
    "score_breakdown": {{
        "savings_rate_score": <number 0-25>,
        "debt_management_score": <number 0-25>,
        "investment_score": <number 0-25>,
        "emergency_preparedness_score": <number 0-25>
    }},
    "summary": "<2-3 sentence overview of financial health>",
    "key_metrics": {{
        "savings_rate": "<percentage>",
        "debt_to_income_ratio": "<percentage>",
        "months_of_emergency_fund": <number>,
        "net_worth": <number>
    }},
    "wealth_killers": [
        {{
            "issue": "<specific issue>",
            "monthly_cost": <dollar amount>,
            "annual_impact": <dollar amount>,
            "severity": "<high|medium|low>"
        }}
    ],
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific actionable step>",
            "expected_impact": "<monthly or annual savings/gain>",
            "timeframe": "<when to do this>",
            "difficulty": "<easy|medium|hard>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


def _build_investment_portfolio_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Build a diversified investment portfolio recommendation based on the following data.

INVESTOR PROFILE:
- Age: {data.get('age', 'Not provided')}
- Risk Tolerance: {data.get('risk_tolerance', 'moderate')}
- Target Retirement Age: {data.get('target_retirement_age', 65)}
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Available for Investing: ${data.get('monthly_available', 'Not provided')}
- Current Investment Accounts: {json.dumps(data.get('investment_accounts', []), indent=2)}
- Total Current Investments: ${data.get('total_investments', 0)}
- Employment Type: {data.get('employment_type', 'Not provided')}
- Has Employer 401k Match: {data.get('employer_match_401k', 'No')}
- Financial Goals: {json.dumps(data.get('financial_goals', []))}
{f'- Additional Context: {context}' if context else ''}

IMPORTANT: Do NOT recommend specific stocks or individual securities. Only recommend broad categories like index funds, bond funds, etc.

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating current portfolio>,
    "summary": "<2-3 sentence overview>",
    "recommended_allocation": {{
        "us_stocks_index": <percentage>,
        "international_stocks_index": <percentage>,
        "bonds_index": <percentage>,
        "reits": <percentage>,
        "cash_equivalents": <percentage>
    }},
    "current_vs_recommended": {{
        "current_allocation": {{}},
        "gaps": ["<list of allocation gaps>"]
    }},
    "account_strategy": [
        {{
            "account_type": "<401k|roth_ira|traditional_ira|hsa|brokerage>",
            "recommended_action": "<what to do>",
            "monthly_contribution": <dollar amount>,
            "rationale": "<why>"
        }}
    ],
    "rebalancing_schedule": "<quarterly|semi-annually|annually>",
    "projected_growth": {{
        "5_year": <projected value>,
        "10_year": <projected value>,
        "20_year": <projected value>,
        "assumptions": "<return rate assumptions used>"
    }},
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "expected_impact": "<benefit>",
            "timeframe": "<when>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


def _build_debt_avalanche_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Calculate the mathematically optimal debt payoff strategy using the debt avalanche method.

DEBT PROFILE:
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Expenses (non-debt): ${data.get('monthly_expenses_non_debt', 'Not provided')}
- Extra Monthly Amount Available for Debt: ${data.get('extra_monthly_payment', 0)}
- Debt Items:
{json.dumps(data.get('debt_items', []), indent=2)}
{f'- Additional Context: {context}' if context else ''}

Analyze using BOTH the avalanche method (highest interest first) and snowball method (lowest balance first), then recommend the optimal approach.

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating debt situation>,
    "summary": "<2-3 sentence overview>",
    "total_debt": <total>,
    "total_minimum_payments": <sum of minimums>,
    "debt_to_income_ratio": "<percentage>",
    "avalanche_strategy": {{
        "payoff_order": [
            {{
                "label": "<debt name>",
                "balance": <amount>,
                "interest_rate": <rate>,
                "payoff_month": <month number>,
                "total_interest_paid": <amount>
            }}
        ],
        "total_interest_paid": <total interest>,
        "debt_free_date": "<month/year>",
        "total_months": <number>
    }},
    "snowball_strategy": {{
        "payoff_order": [
            {{
                "label": "<debt name>",
                "balance": <amount>,
                "interest_rate": <rate>,
                "payoff_month": <month number>,
                "total_interest_paid": <amount>
            }}
        ],
        "total_interest_paid": <total interest>,
        "debt_free_date": "<month/year>",
        "total_months": <number>
    }},
    "recommended_strategy": "<avalanche|snowball>",
    "interest_savings_vs_minimum": <dollar amount saved>,
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "expected_impact": "<benefit>",
            "timeframe": "<when>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


def _build_hidden_money_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Identify spending leaks, unnecessary expenses, and hidden money in the following financial data.

SPENDING PROFILE:
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Expenses: ${data.get('monthly_expenses', 'Not provided')}
- Expense Categories:
{json.dumps(data.get('expense_categories', []), indent=2)}
- Subscriptions Identified:
{json.dumps(data.get('subscriptions', []), indent=2)}
- Number of Dependents: {data.get('dependents', 0)}
- Location (State): {data.get('state', 'Not provided')}
{f'- Additional Context: {context}' if context else ''}

Analyze spending patterns against national benchmarks for similar income/household size. Identify specific areas where spending exceeds norms.

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating spending efficiency>,
    "summary": "<2-3 sentence overview>",
    "monthly_income": <amount>,
    "monthly_expenses": <amount>,
    "savings_gap": <income minus expenses>,
    "spending_analysis": [
        {{
            "category": "<category name>",
            "current_monthly": <amount>,
            "benchmark_monthly": <typical amount for similar household>,
            "difference": <overspend amount>,
            "status": "<over|at|under> benchmark",
            "suggestion": "<specific suggestion to reduce>"
        }}
    ],
    "subscription_audit": [
        {{
            "subscription": "<name>",
            "monthly_cost": <amount>,
            "usage_assessment": "<high|medium|low|unknown>",
            "recommendation": "<keep|downgrade|cancel|negotiate>",
            "potential_savings": <monthly amount>
        }}
    ],
    "hidden_money_found": {{
        "total_monthly_savings": <total recoverable>,
        "total_annual_savings": <annual amount>,
        "easy_wins": ["<list of quick changes>"],
        "moderate_changes": ["<list of moderate lifestyle adjustments>"],
        "aggressive_options": ["<list of bigger changes>"]
    }},
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "monthly_savings": <dollar amount>,
            "difficulty": "<easy|medium|hard>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


def _build_tax_strategy_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Analyze the following financial profile for tax optimization opportunities.

TAX PROFILE:
- Annual Income: ${data.get('annual_income', 'Not provided')}
- Employment Type: {data.get('employment_type', 'Not provided')}
- Filing Status: {data.get('filing_status', 'Not provided')}
- State of Residence: {data.get('state', 'Not provided')}
- Dependents: {data.get('dependents', 0)}
- Income Sources:
{json.dumps(data.get('income_sources', []), indent=2)}
- Current Retirement Contributions: {json.dumps(data.get('retirement_contributions', {}), indent=2)}
- Owns Home: {data.get('owns_home', False)}
- Has HSA-Eligible Health Plan: {data.get('has_hsa', False)}
- Charitable Donations: ${data.get('charitable_donations', 0)}/year
- Student Loan Interest: ${data.get('student_loan_interest', 0)}/year
{f'- Additional Context: {context}' if context else ''}

IMPORTANT: Do not provide specific tax filing advice. Focus on general strategies and potential deductions/credits to discuss with a tax professional.

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating tax efficiency>,
    "summary": "<2-3 sentence overview>",
    "estimated_tax_bracket": "<federal bracket percentage>",
    "estimated_effective_rate": "<effective tax rate>",
    "missed_deductions": [
        {{
            "deduction": "<deduction name>",
            "estimated_value": <dollar amount>,
            "eligibility": "<likely|possible|needs_verification>",
            "description": "<how to claim>"
        }}
    ],
    "missed_credits": [
        {{
            "credit": "<credit name>",
            "estimated_value": <dollar amount>,
            "eligibility": "<likely|possible|needs_verification>",
            "description": "<how to claim>"
        }}
    ],
    "tax_advantaged_accounts": [
        {{
            "account_type": "<401k|IRA|HSA|529|etc>",
            "current_contribution": <amount>,
            "recommended_contribution": <amount>,
            "annual_tax_savings": <estimated savings>,
            "rationale": "<why>"
        }}
    ],
    "estimated_total_savings": <annual tax savings if all recommendations followed>,
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "estimated_savings": <dollar amount>,
            "deadline": "<when to act>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial or tax advice. Consult a qualified tax professional for personalized guidance."
}}"""


def _build_emergency_fund_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Calculate the ideal emergency fund and create a plan to build it.

FINANCIAL PROFILE:
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Essential Expenses: ${data.get('monthly_essential_expenses', 'Not provided')}
- Monthly Total Expenses: ${data.get('monthly_expenses', 'Not provided')}
- Current Emergency Savings: ${data.get('current_savings', 0)}
- Employment Type: {data.get('employment_type', 'Not provided')}
- Number of Income Sources: {data.get('num_income_sources', 1)}
- Dependents: {data.get('dependents', 0)}
- Has Disability Insurance: {data.get('has_disability_insurance', False)}
- Has Health Insurance: {data.get('has_health_insurance', True)}
- Job Stability Assessment: {data.get('job_stability', 'moderate')}
- Monthly Amount Available to Save: ${data.get('monthly_available_to_save', 'Not provided')}
{f'- Additional Context: {context}' if context else ''}

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating emergency preparedness>,
    "summary": "<2-3 sentence overview>",
    "target_fund": {{
        "minimum_months": <3-12 based on risk factors>,
        "minimum_amount": <dollar amount>,
        "recommended_months": <optimal months>,
        "recommended_amount": <dollar amount>,
        "rationale": "<why this target>"
    }},
    "current_status": {{
        "current_amount": <current savings>,
        "months_covered": <number>,
        "gap_amount": <how much more needed>,
        "percent_funded": <percentage>
    }},
    "savings_plan": {{
        "monthly_savings_target": <amount>,
        "months_to_target": <number>,
        "milestone_schedule": [
            {{
                "month": <month number>,
                "cumulative_saved": <amount>,
                "months_covered": <number>
            }}
        ]
    }},
    "account_recommendations": [
        {{
            "account_type": "<HYSA|money_market|t_bills>",
            "rationale": "<why>",
            "typical_apy": "<current rates>"
        }}
    ],
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "impact": "<benefit>",
            "timeframe": "<when>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


def _build_retirement_roadmap_prompt(data: dict, context: Optional[str] = None) -> str:
    return f"""Project retirement timeline and identify strategies to accelerate it.

RETIREMENT PROFILE:
- Current Age: {data.get('age', 'Not provided')}
- Target Retirement Age: {data.get('target_retirement_age', 65)}
- Monthly Income: ${data.get('monthly_income', 'Not provided')}
- Monthly Expenses: ${data.get('monthly_expenses', 'Not provided')}
- Expected Retirement Monthly Expenses: ${data.get('retirement_expenses', 'Not provided')}
- Current Retirement Savings: ${data.get('current_retirement_savings', 0)}
- Monthly Retirement Contributions: ${data.get('monthly_contributions', 0)}
- Investment Accounts: {json.dumps(data.get('investment_accounts', []), indent=2)}
- Employer 401k Match: {data.get('employer_match_401k', 'None')}
- Expected Social Security (monthly): ${data.get('expected_social_security', 'Unknown')}
- Other Expected Retirement Income: ${data.get('other_retirement_income', 0)}/month
- Risk Tolerance: {data.get('risk_tolerance', 'moderate')}
{f'- Additional Context: {context}' if context else ''}

Use the 4% rule for safe withdrawal rate calculations. Use conservative return assumptions (7% pre-retirement, 5% during retirement, 3% inflation).

Respond with this exact JSON structure:
{{
    "health_score": <number 0-100 rating retirement readiness>,
    "summary": "<2-3 sentence overview>",
    "current_trajectory": {{
        "projected_retirement_age": <age>,
        "projected_nest_egg_at_retirement": <amount>,
        "projected_monthly_income_in_retirement": <amount>,
        "income_replacement_ratio": "<percentage>",
        "shortfall_or_surplus": <monthly amount, negative if shortfall>
    }},
    "optimized_trajectory": {{
        "projected_retirement_age": <age, earlier if possible>,
        "changes_required": ["<list of changes>"],
        "projected_nest_egg_at_retirement": <amount>,
        "projected_monthly_income_in_retirement": <amount>,
        "years_accelerated": <number>
    }},
    "acceleration_strategies": [
        {{
            "strategy": "<specific strategy>",
            "monthly_impact": <additional savings/investment>,
            "years_saved": <years cut from retirement date>,
            "difficulty": "<easy|medium|hard>"
        }}
    ],
    "milestone_timeline": [
        {{
            "age": <age>,
            "milestone": "<what happens>",
            "projected_net_worth": <amount>
        }}
    ],
    "action_plan": [
        {{
            "priority": <1-5>,
            "action": "<specific step>",
            "impact": "<benefit>",
            "timeframe": "<when>"
        }}
    ],
    "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice. Consult a qualified financial advisor for personalized guidance."
}}"""


MODULE_PROMPTS = {
    "personal_finance_audit": _build_personal_finance_audit_prompt,
    "investment_portfolio": _build_investment_portfolio_prompt,
    "debt_avalanche": _build_debt_avalanche_prompt,
    "hidden_money": _build_hidden_money_prompt,
    "tax_strategy": _build_tax_strategy_prompt,
    "emergency_fund": _build_emergency_fund_prompt,
    "retirement_roadmap": _build_retirement_roadmap_prompt,
}

# Singleton engine instance
ai_engine = AIAnalysisEngine()
