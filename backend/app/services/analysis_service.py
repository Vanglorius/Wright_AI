"""Service layer for managing analysis runs and coordinating data for the AI engine."""

import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis import AnalysisRun, AnalysisResult, AnalysisHistory, AnalysisStatus, ModuleType
from app.models.user import User
from app.models.financial_profile import FinancialProfile
from app.models.debt_item import DebtItem
from app.models.expense_category import ExpenseCategory
from app.models.income_source import IncomeSource
from app.models.investment_account import InvestmentAccount
from app.services.ai_engine import ai_engine

logger = logging.getLogger(__name__)


class AnalysisService:
    """Coordinates data gathering, AI analysis, and result storage."""

    async def get_module_data(
        self, db: AsyncSession, user: User, module_type: str
    ) -> dict:
        """Gather the relevant financial data for a specific module."""
        # Load financial profile
        result = await db.execute(
            select(FinancialProfile).where(FinancialProfile.user_id == user.id)
        )
        profile = result.scalar_one_or_none()

        base_data = {}
        if profile:
            base_data = {
                "monthly_income": profile.monthly_income,
                "monthly_expenses": profile.monthly_expenses,
                "expenses_breakdown": profile.monthly_expenses_breakdown or {},
                "total_debt": profile.total_debt,
                "total_savings": profile.total_savings,
                "total_investments": profile.total_investments,
                "age": profile.age,
                "dependents": profile.dependents,
                "filing_status": profile.filing_status,
                "state": profile.state_of_residence,
                "employment_type": profile.employment_type,
                "target_retirement_age": profile.target_retirement_age,
                "financial_goals": profile.financial_goals or [],
                "risk_tolerance": profile.risk_tolerance,
            }

        # Module-specific data enrichment
        if module_type in ("debt_avalanche", "personal_finance_audit"):
            debts = await db.execute(
                select(DebtItem).where(DebtItem.user_id == user.id)
            )
            base_data["debt_items"] = [
                {
                    "label": d.label,
                    "type": d.debt_type.value if hasattr(d.debt_type, 'value') else d.debt_type,
                    "balance": d.balance,
                    "interest_rate": d.interest_rate,
                    "minimum_payment": d.minimum_payment,
                }
                for d in debts.scalars().all()
            ]
            if base_data.get("monthly_income") and base_data.get("monthly_expenses"):
                min_payments = sum(d["minimum_payment"] for d in base_data["debt_items"])
                base_data["extra_monthly_payment"] = max(
                    0,
                    (base_data["monthly_income"] - base_data["monthly_expenses"]) - min_payments,
                )
                base_data["monthly_expenses_non_debt"] = (
                    base_data["monthly_expenses"] - min_payments
                )

        if module_type in ("hidden_money", "personal_finance_audit"):
            expenses = await db.execute(
                select(ExpenseCategory).where(ExpenseCategory.user_id == user.id)
            )
            all_expenses = expenses.scalars().all()
            base_data["expense_categories"] = [
                {
                    "category": e.category,
                    "monthly_amount": e.monthly_amount,
                    "is_essential": e.is_essential,
                    "is_subscription": e.is_subscription,
                    "notes": e.notes,
                }
                for e in all_expenses
            ]
            base_data["subscriptions"] = [
                {
                    "name": e.category,
                    "monthly_cost": e.monthly_amount,
                    "notes": e.notes,
                }
                for e in all_expenses
                if e.is_subscription
            ]
            base_data["monthly_essential_expenses"] = sum(
                e.monthly_amount for e in all_expenses if e.is_essential
            )

        if module_type in ("tax_strategy", "personal_finance_audit"):
            incomes = await db.execute(
                select(IncomeSource).where(IncomeSource.user_id == user.id)
            )
            all_incomes = incomes.scalars().all()
            base_data["income_sources"] = [
                {
                    "source_type": i.source_type,
                    "amount": i.amount,
                    "frequency": i.frequency.value if hasattr(i.frequency, 'value') else i.frequency,
                    "is_w2": i.is_w2,
                    "is_1099": i.is_1099,
                }
                for i in all_incomes
            ]
            if base_data.get("monthly_income"):
                base_data["annual_income"] = base_data["monthly_income"] * 12
            base_data["num_income_sources"] = len(all_incomes)
            # Aggregate retirement contributions
            base_data["retirement_contributions"] = {}

        if module_type in ("investment_portfolio", "retirement_roadmap", "personal_finance_audit"):
            investments = await db.execute(
                select(InvestmentAccount).where(InvestmentAccount.user_id == user.id)
            )
            all_investments = investments.scalars().all()
            base_data["investment_accounts"] = [
                {
                    "account_type": inv.account_type.value if hasattr(inv.account_type, 'value') else inv.account_type,
                    "label": inv.account_label,
                    "balance": inv.balance,
                    "monthly_contribution": inv.monthly_contribution,
                    "allocation": inv.allocation or {},
                }
                for inv in all_investments
            ]
            base_data["current_retirement_savings"] = sum(
                inv.balance for inv in all_investments
            )
            base_data["monthly_contributions"] = sum(
                inv.monthly_contribution for inv in all_investments
            )
            if base_data.get("monthly_income") and base_data.get("monthly_expenses"):
                base_data["monthly_available"] = max(
                    0,
                    base_data["monthly_income"] - base_data["monthly_expenses"],
                )

        if module_type == "emergency_fund":
            expenses = await db.execute(
                select(ExpenseCategory).where(ExpenseCategory.user_id == user.id)
            )
            all_expenses = expenses.scalars().all()
            base_data["monthly_essential_expenses"] = sum(
                e.monthly_amount for e in all_expenses if e.is_essential
            )
            base_data["current_savings"] = base_data.get("total_savings", 0)
            if base_data.get("monthly_income") and base_data.get("monthly_expenses"):
                base_data["monthly_available_to_save"] = max(
                    0,
                    base_data["monthly_income"] - base_data["monthly_expenses"],
                )

        return base_data

    async def run_analysis(
        self,
        db: AsyncSession,
        user: User,
        module_type: str,
        additional_context: Optional[str] = None,
    ) -> AnalysisRun:
        """Execute a full analysis run for a given module."""
        # Gather data
        user_data = await self.get_module_data(db, user, module_type)

        # Create analysis run record
        run = AnalysisRun(
            user_id=user.id,
            module_type=ModuleType(module_type),
            input_data=user_data,
            status=AnalysisStatus.PROCESSING,
        )
        db.add(run)
        await db.flush()

        try:
            # Execute AI analysis
            ai_result = await ai_engine.analyze(module_type, user_data, additional_context)

            # Store result
            health_score = ai_result.get("health_score")
            recommendations = ai_result.get("action_plan", [])
            summary = ai_result.get("summary", "")
            confidence = ai_result.get("confidence")

            result = AnalysisResult(
                run_id=run.id,
                module_type=ModuleType(module_type),
                health_score=health_score,
                result_data=ai_result,
                recommendations=recommendations,
                summary=summary,
                confidence=confidence,
            )
            db.add(result)

            # Record health score in history for trend tracking
            if health_score is not None:
                history_entry = AnalysisHistory(
                    user_id=user.id,
                    metric_name=f"{module_type}_health_score",
                    metric_value=health_score,
                    module_type=ModuleType(module_type),
                )
                db.add(history_entry)

            run.status = AnalysisStatus.COMPLETED
            run.completed_at = datetime.now(timezone.utc)

        except Exception as e:
            logger.error(f"Analysis failed for user {user.id}, module {module_type}: {e}")
            run.status = AnalysisStatus.FAILED
            run.error_message = str(e)

        await db.flush()
        return run

    async def get_latest_result(
        self, db: AsyncSession, user_id: int, module_type: str
    ) -> Optional[AnalysisResult]:
        """Get the most recent successful analysis result for a module."""
        result = await db.execute(
            select(AnalysisResult)
            .join(AnalysisRun)
            .where(
                AnalysisRun.user_id == user_id,
                AnalysisRun.module_type == ModuleType(module_type),
                AnalysisRun.status == AnalysisStatus.COMPLETED,
            )
            .order_by(desc(AnalysisRun.created_at))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_dashboard_data(self, db: AsyncSession, user_id: int) -> dict:
        """Aggregate data across all modules for the dashboard."""
        module_scores = {}
        top_recommendations = []

        for module_type in ModuleType:
            latest = await self.get_latest_result(db, user_id, module_type.value)
            if latest:
                module_scores[module_type.value] = latest.health_score
                if latest.recommendations:
                    for rec in latest.recommendations[:2]:
                        rec["module"] = module_type.value
                        top_recommendations.append(rec)
            else:
                module_scores[module_type.value] = None

        # Calculate overall health score (average of available module scores)
        scored_modules = [s for s in module_scores.values() if s is not None]
        overall_score = sum(scored_modules) / len(scored_modules) if scored_modules else None

        # Get recent analysis runs
        recent_runs = await db.execute(
            select(AnalysisRun)
            .where(AnalysisRun.user_id == user_id)
            .order_by(desc(AnalysisRun.created_at))
            .limit(10)
        )

        # Get financial snapshot
        profile_result = await db.execute(
            select(FinancialProfile).where(FinancialProfile.user_id == user_id)
        )
        profile = profile_result.scalar_one_or_none()

        financial_snapshot = {}
        if profile:
            financial_snapshot = {
                "monthly_income": profile.monthly_income,
                "monthly_expenses": profile.monthly_expenses,
                "total_debt": profile.total_debt,
                "total_savings": profile.total_savings,
                "total_investments": profile.total_investments,
                "net_worth": (
                    (profile.total_savings or 0)
                    + (profile.total_investments or 0)
                    - (profile.total_debt or 0)
                ),
            }

        # Sort recommendations by priority
        top_recommendations.sort(key=lambda x: x.get("priority", 99))

        return {
            "overall_health_score": overall_score,
            "module_scores": module_scores,
            "recent_analyses": recent_runs.scalars().all(),
            "top_recommendations": top_recommendations[:10],
            "financial_snapshot": financial_snapshot,
        }

    async def get_analysis_history(
        self, db: AsyncSession, user_id: int, module_type: Optional[str] = None
    ) -> list[AnalysisHistory]:
        """Get historical metric data for trend tracking."""
        query = select(AnalysisHistory).where(AnalysisHistory.user_id == user_id)
        if module_type:
            query = query.where(AnalysisHistory.module_type == ModuleType(module_type))
        query = query.order_by(desc(AnalysisHistory.recorded_at)).limit(100)

        result = await db.execute(query)
        return result.scalars().all()


analysis_service = AnalysisService()
