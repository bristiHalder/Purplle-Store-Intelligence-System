from fastapi import APIRouter
from ..services.analytics_engine import AnalyticsEngine

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])

@router.get("/footfall")
async def get_footfall(store_id: str = None):
    return AnalyticsEngine.get_footfall(store_id)

@router.get("/dwell-times")
async def get_dwell_times(zone_id: str = None):
    return AnalyticsEngine.get_dwell_times(zone_id)

@router.get("/conversion")
async def get_conversion_funnel(store_id: str = None):
    return AnalyticsEngine.get_conversion_funnel(store_id)

@router.get("/queue")
async def get_queue_analytics():
    return AnalyticsEngine.get_queue_analytics()

@router.get("/demographics")
async def get_demographics():
    return AnalyticsEngine.get_demographics()

@router.get("/heatmap")
async def get_heatmap():
    return AnalyticsEngine.get_heatmap()

@router.get("/pos-correlation")
async def get_pos_correlation():
    return AnalyticsEngine.get_pos_correlation()

@router.get("/dashboard")
async def get_dashboard_summary():
    return AnalyticsEngine.get_dashboard_summary()
