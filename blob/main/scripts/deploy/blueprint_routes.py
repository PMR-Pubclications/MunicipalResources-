from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel
from scripts.models.blueprint_estimator import BlueprintItem, estimate_blueprint

router = APIRouter(prefix="/api/v1/blueprint", tags=["Blueprint Estimator"])


class BlueprintItemInput(BaseModel):
    item_id: str
    name: str
    category: str = "Structural"
    unit: str = "unit"
    length: float = 0.0
    width: float = 0.0
    height_or_thickness: float = 0.0
    explicit_quantity: Optional[float] = None
    scale_factor: float = 1.0
    waste_factor: float = 0.10
    unit_cost: float = 0.0
    labor_hours_per_unit: float = 0.25
    crew_trade: str = "General"


class BlueprintEstimateRequest(BaseModel):
    blueprint_id: str = "BP-001"
    items: List[BlueprintItemInput]
    project_duration_days: float = 10.0
    hours_per_day: float = 8.0
    labor_rate_per_hour: float = 0.0


@router.post("/estimate")
def estimate_from_blueprint(req: BlueprintEstimateRequest):
    try:
        parsed_items = [BlueprintItem(**item.model_dump()) for item in req.items]
        summary = estimate_blueprint(
            blueprint_id=req.blueprint_id,
            items=parsed_items,
            project_duration_days=req.project_duration_days,
            hours_per_day=req.hours_per_day,
            labor_rate_per_hour=req.labor_rate_per_hour,
        )
        return {"status": "ok", "estimate": summary}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
