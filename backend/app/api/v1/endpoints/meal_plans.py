import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db, get_current_user
from app.schemas.meal_plan import (
    GenerateMealPlanRequest, MealPlanResponse, ReplaceMealRequest,
    SelectMealOptionRequest, MealActionRequest, MealPlanMealResponse
)
from app.services.meal_plan_service import MealPlanService
from app.core.rate_limiter import limiter
from app.models.enums import SubscriptionTier
from app.models.user import User
from app.core.feature_gate import check_feature_limit

router = APIRouter(prefix="/meal-plans", tags=["meal_plans"])

@router.post("/generate", response_model=MealPlanResponse, status_code=201, dependencies=[Depends(check_feature_limit("plan_regenerations_per_week"))])
@limiter.limit("5/hour")
async def generate_meal_plan(
    request: Request,
    payload: GenerateMealPlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = MealPlanService(db)
    try:
        meal_plan = await service.generate_meal_plan(current_user.id, payload.week_start_date)
        return meal_plan
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/active", response_model=MealPlanResponse)
async def get_active_meal_plan(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = MealPlanService(db)
    meal_plan = await service.get_active_meal_plan(current_user.id)
    if not meal_plan:
        raise HTTPException(status_code=404, detail="No active meal plan found")
    return meal_plan

@router.post("/meals/{meal_id}/replace", response_model=MealPlanMealResponse, dependencies=[Depends(check_feature_limit("meal_replacements_per_day"))])
@limiter.limit("30/hour")
async def replace_meal(
    meal_id: uuid.UUID,
    request: Request,
    payload: ReplaceMealRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = MealPlanService(db)
    try:
        meal = await service.replace_meal(meal_id, current_user.id, payload.reason, payload.exclude_recipe_ids)
        return meal
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/meals/{meal_id}/select", response_model=MealPlanMealResponse)
async def select_meal_option(
    meal_id: uuid.UUID,
    request: SelectMealOptionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = MealPlanService(db)
    try:
        meal = await service.select_option(meal_id, current_user.id, request.recipe_id)
        return meal
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/meals/{meal_id}/action")
async def record_meal_action(
    meal_id: uuid.UUID,
    request: MealActionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = MealPlanService(db)
    try:
        await service.record_meal_action(meal_id, current_user.id, request.action)
        return {"status": "success"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
