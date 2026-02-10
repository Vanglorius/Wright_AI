"""CRUD routes for financial data: debts, expenses, income sources, investment accounts."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.debt_item import DebtItem
from app.models.expense_category import ExpenseCategory
from app.models.income_source import IncomeSource
from app.models.investment_account import InvestmentAccount
from app.schemas.financial_data import (
    DebtItemCreate, DebtItemUpdate, DebtItemResponse,
    ExpenseCategoryCreate, ExpenseCategoryUpdate, ExpenseCategoryResponse,
    IncomeSourceCreate, IncomeSourceUpdate, IncomeSourceResponse,
    InvestmentAccountCreate, InvestmentAccountUpdate, InvestmentAccountResponse,
)

router = APIRouter(tags=["Financial Data"])

# ──────────────────────────────────────────────
# DEBT ITEMS
# ──────────────────────────────────────────────


@router.get("/debts", response_model=list[DebtItemResponse])
async def list_debts(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DebtItem).where(DebtItem.user_id == user.id))
    return result.scalars().all()


@router.post("/debts", response_model=DebtItemResponse, status_code=201)
async def create_debt(
    data: DebtItemCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    item = DebtItem(user_id=user.id, **data.model_dump())
    db.add(item)
    await db.flush()
    return item


@router.put("/debts/{debt_id}", response_model=DebtItemResponse)
async def update_debt(
    debt_id: int, data: DebtItemUpdate,
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(DebtItem).where(DebtItem.id == debt_id, DebtItem.user_id == user.id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Debt item not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.flush()
    return item


@router.delete("/debts/{debt_id}", status_code=204)
async def delete_debt(
    debt_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(DebtItem).where(DebtItem.id == debt_id, DebtItem.user_id == user.id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Debt item not found")
    await db.delete(item)


# ──────────────────────────────────────────────
# EXPENSE CATEGORIES
# ──────────────────────────────────────────────


@router.get("/expenses", response_model=list[ExpenseCategoryResponse])
async def list_expenses(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ExpenseCategory).where(ExpenseCategory.user_id == user.id))
    return result.scalars().all()


@router.post("/expenses", response_model=ExpenseCategoryResponse, status_code=201)
async def create_expense(
    data: ExpenseCategoryCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    item = ExpenseCategory(user_id=user.id, **data.model_dump())
    db.add(item)
    await db.flush()
    return item


@router.put("/expenses/{expense_id}", response_model=ExpenseCategoryResponse)
async def update_expense(
    expense_id: int, data: ExpenseCategoryUpdate,
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ExpenseCategory).where(ExpenseCategory.id == expense_id, ExpenseCategory.user_id == user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Expense category not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.flush()
    return item


@router.delete("/expenses/{expense_id}", status_code=204)
async def delete_expense(
    expense_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ExpenseCategory).where(ExpenseCategory.id == expense_id, ExpenseCategory.user_id == user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Expense category not found")
    await db.delete(item)


# ──────────────────────────────────────────────
# INCOME SOURCES
# ──────────────────────────────────────────────


@router.get("/income", response_model=list[IncomeSourceResponse])
async def list_income_sources(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(IncomeSource).where(IncomeSource.user_id == user.id))
    return result.scalars().all()


@router.post("/income", response_model=IncomeSourceResponse, status_code=201)
async def create_income_source(
    data: IncomeSourceCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    item = IncomeSource(user_id=user.id, **data.model_dump())
    db.add(item)
    await db.flush()
    return item


@router.put("/income/{income_id}", response_model=IncomeSourceResponse)
async def update_income_source(
    income_id: int, data: IncomeSourceUpdate,
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(IncomeSource).where(IncomeSource.id == income_id, IncomeSource.user_id == user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Income source not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.flush()
    return item


@router.delete("/income/{income_id}", status_code=204)
async def delete_income_source(
    income_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(IncomeSource).where(IncomeSource.id == income_id, IncomeSource.user_id == user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Income source not found")
    await db.delete(item)


# ──────────────────────────────────────────────
# INVESTMENT ACCOUNTS
# ──────────────────────────────────────────────


@router.get("/investments", response_model=list[InvestmentAccountResponse])
async def list_investments(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(InvestmentAccount).where(InvestmentAccount.user_id == user.id))
    return result.scalars().all()


@router.post("/investments", response_model=InvestmentAccountResponse, status_code=201)
async def create_investment(
    data: InvestmentAccountCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    item = InvestmentAccount(user_id=user.id, **data.model_dump())
    db.add(item)
    await db.flush()
    return item


@router.put("/investments/{investment_id}", response_model=InvestmentAccountResponse)
async def update_investment(
    investment_id: int, data: InvestmentAccountUpdate,
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(InvestmentAccount).where(
            InvestmentAccount.id == investment_id, InvestmentAccount.user_id == user.id
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Investment account not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.flush()
    return item


@router.delete("/investments/{investment_id}", status_code=204)
async def delete_investment(
    investment_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(InvestmentAccount).where(
            InvestmentAccount.id == investment_id, InvestmentAccount.user_id == user.id
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Investment account not found")
    await db.delete(item)
