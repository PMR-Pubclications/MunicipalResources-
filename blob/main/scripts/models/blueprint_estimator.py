import math
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional


@dataclass
class BlueprintItem:
    item_id: str
    name: str
    category: str
    unit: str
    length: float = 0.0
    width: float = 0.0
    height_or_thickness: float = 0.0
    explicit_quantity: Optional[float] = None
    scale_factor: float = 1.0
    waste_factor: float = 0.10
    unit_cost: float = 0.0
    labor_hours_per_unit: float = 0.25
    crew_trade: str = "General"


def calculate_item_quantity(item: BlueprintItem) -> float:
    scale = max(float(item.scale_factor), 1e-9)
    waste = max(float(item.waste_factor), 0.0)

    if item.explicit_quantity is not None:
        base_qty = float(item.explicit_quantity) * scale
    elif item.height_or_thickness > 0 and item.width > 0 and item.length > 0:
        base_qty = (item.length * scale) * (item.width * scale) * (item.height_or_thickness * scale)
    elif item.width > 0 and item.length > 0:
        base_qty = (item.length * scale) * (item.width * scale)
    else:
        base_qty = item.length * scale

    return base_qty * (1.0 + waste)


def estimate_blueprint(
    blueprint_id: str,
    items: List[BlueprintItem],
    project_duration_days: float = 10.0,
    hours_per_day: float = 8.0,
    labor_rate_per_hour: float = 0.0,
) -> Dict[str, Any]:
    safe_days = max(float(project_duration_days), 0.1)
    safe_hours_day = max(float(hours_per_day), 0.1)
    total_available_hours_per_person = safe_days * safe_hours_day

    line_breakdowns: List[Dict[str, Any]] = []
    total_material_cost = 0.0
    total_labor_hours = 0.0
    crew_hours_by_trade: Dict[str, float] = {}

    for item in items:
        qty = calculate_item_quantity(item)
        mat_cost = qty * float(item.unit_cost)
        labor_hrs = qty * float(item.labor_hours_per_unit)

        total_material_cost += mat_cost
        total_labor_hours += labor_hrs

        trade = item.crew_trade or "General"
        crew_hours_by_trade[trade] = crew_hours_by_trade.get(trade, 0.0) + labor_hrs

        line_breakdowns.append({
            "item_id": item.item_id,
            "name": item.name,
            "category": item.category,
            "crew_trade": trade,
            "unit": item.unit,
            "material_quantity": round(qty, 4),
            "unit_cost": round(float(item.unit_cost), 2),
            "material_cost": round(mat_cost, 2),
            "labor_hours": round(labor_hrs, 2),
            "men_needed_for_item_on_schedule": math.ceil(labor_hrs / total_available_hours_per_person) if labor_hrs > 0 else 0,
        })

    overall_men_required = (
        math.ceil(total_labor_hours / total_available_hours_per_person)
        if total_labor_hours > 0
        else 0
    )

    trade_crew_breakdown = {
        trade: {
            "labor_hours": round(hrs, 2),
            "men_required": math.ceil(hrs / total_available_hours_per_person) if hrs > 0 else 0,
        }
        for trade, hrs in crew_hours_by_trade.items()
    }

    total_labor_cost = round(total_labor_hours * float(labor_rate_per_hour), 2)

    return {
        "blueprint_id": blueprint_id,
        "duration_days": safe_days,
        "hours_per_day": safe_hours_day,
        "total_material_cost": round(total_material_cost, 2),
        "total_labor_hours": round(total_labor_hours, 2),
        "total_men_required": overall_men_required,
        "estimated_labor_cost": total_labor_cost,
        "combined_material_and_labor_cost": round(total_material_cost + total_labor_cost, 2),
        "crew_by_trade": trade_crew_breakdown,
        "items": line_breakdowns,
    }
