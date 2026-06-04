from fastapi import APIRouter
from ..services.anomaly_detector import AnomalyDetector

router = APIRouter(prefix="/api/v1/anomalies", tags=["anomalies"])

@router.get("")
async def get_anomalies(resolved: bool = False):
    """Get list of detected anomalies."""
    return AnomalyDetector.get_anomalies(resolved)

@router.post("/run")
async def run_detection():
    """Manually trigger anomaly detection."""
    anomalies = AnomalyDetector.detect_anomalies()
    return {"status": "success", "detected_count": len(anomalies), "anomalies": anomalies}
