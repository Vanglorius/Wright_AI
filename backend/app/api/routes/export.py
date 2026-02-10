"""Export analysis results to PDF and CSV."""

import csv
import io
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, SubscriptionTier
from app.models.analysis import ModuleType, MODULE_INFO
from app.services.analysis_service import analysis_service

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/{module_type}/csv")
async def export_csv(
    module_type: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Export module analysis results as CSV."""
    if user.subscription_tier == SubscriptionTier.FREE:
        raise HTTPException(status_code=403, detail="Export requires a Premium or Pro subscription")

    try:
        ModuleType(module_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid module type: {module_type}")

    result = await analysis_service.get_latest_result(db, user.id, module_type)
    if not result:
        raise HTTPException(status_code=404, detail="No analysis results to export")

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    module_name = MODULE_INFO[ModuleType(module_type)]["name"]
    writer.writerow([f"AI Finance Coach - {module_name}"])
    writer.writerow([f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"])
    writer.writerow([])

    # Health Score
    if result.health_score is not None:
        writer.writerow(["Health Score", f"{result.health_score}/100"])
        writer.writerow([])

    # Summary
    if result.summary:
        writer.writerow(["Summary"])
        writer.writerow([result.summary])
        writer.writerow([])

    # Recommendations
    if result.recommendations:
        writer.writerow(["Recommendations"])
        writer.writerow(["Priority", "Action", "Expected Impact", "Timeframe"])
        for rec in result.recommendations:
            writer.writerow([
                rec.get("priority", ""),
                rec.get("action", ""),
                rec.get("expected_impact", rec.get("impact", "")),
                rec.get("timeframe", ""),
            ])
        writer.writerow([])

    # Detailed Results — flatten JSON
    writer.writerow(["Detailed Analysis"])
    _flatten_dict_to_csv(writer, result.result_data)

    # Disclaimer
    writer.writerow([])
    writer.writerow(["DISCLAIMER: This analysis is for educational purposes only and does not constitute financial advice."])

    output.seek(0)
    filename = f"ai_finance_coach_{module_type}_{datetime.utcnow().strftime('%Y%m%d')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/{module_type}/json")
async def export_json(
    module_type: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Export module analysis results as JSON."""
    if user.subscription_tier == SubscriptionTier.FREE:
        raise HTTPException(status_code=403, detail="Export requires a Premium or Pro subscription")

    try:
        ModuleType(module_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid module type: {module_type}")

    result = await analysis_service.get_latest_result(db, user.id, module_type)
    if not result:
        raise HTTPException(status_code=404, detail="No analysis results to export")

    module_name = MODULE_INFO[ModuleType(module_type)]["name"]
    export_data = {
        "platform": "AI Finance Coach",
        "module": module_name,
        "generated_at": datetime.utcnow().isoformat(),
        "health_score": result.health_score,
        "summary": result.summary,
        "recommendations": result.recommendations,
        "detailed_analysis": result.result_data,
        "disclaimer": "This analysis is for educational purposes only and does not constitute financial advice.",
    }

    output = io.BytesIO(json.dumps(export_data, indent=2).encode())
    filename = f"ai_finance_coach_{module_type}_{datetime.utcnow().strftime('%Y%m%d')}.json"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def _flatten_dict_to_csv(writer, data, prefix=""):
    """Recursively flatten a dict into CSV rows."""
    if isinstance(data, dict):
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, (dict, list)):
                _flatten_dict_to_csv(writer, value, full_key)
            else:
                writer.writerow([full_key, str(value)])
    elif isinstance(data, list):
        for i, item in enumerate(data):
            _flatten_dict_to_csv(writer, item, f"{prefix}[{i}]")
