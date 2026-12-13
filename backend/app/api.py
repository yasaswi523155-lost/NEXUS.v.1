from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from backend.app.modules.module_1_low_visibility.service import assess_low_visibility
from backend.app.modules.module_2_night_vehicle_detection.service import vehicle_status
from backend.app.modules.module_3_accident_risk_estimation.service import estimate_risk
from backend.app.modules.module_6_people_animals_detection.service import people_animals_status


router = APIRouter(tags=["laptop-system"])


class ManualBlinkInput(BaseModel):
    enabled: bool


class PrivacyInput(BaseModel):
    retention_hours: int = Field(default=24, ge=1, le=720)


class VolumeInput(BaseModel):
    volume: float = Field(default=0.7, ge=0.0, le=1.0)


@router.get("/api/system/status")
async def system_status(request: Request):
    snapshot = request.app.state.runtime.snapshot()
    m1 = assess_low_visibility(snapshot["sensor"])
    m3 = estimate_risk(snapshot["sensor"], snapshot["drowsiness"])
    return {
        "mode": "LAPTOP_SIMULATION",
        "camera": snapshot["camera"],
        "drowsiness": snapshot["drowsiness"],
        "simulation": snapshot["simulation"],
        "sensor": snapshot["sensor"],
        "risk": m3,
        "m1": m1,
        "m2": vehicle_status(),
        "m4": snapshot["drowsiness"],
        "m5": request.app.state.privacy.status(),
        "m6": people_animals_status(),
        "events": snapshot["events"],
    }


@router.get("/api/dashboard/overview")
async def dashboard_overview(request: Request):
    snapshot = request.app.state.runtime.snapshot()
    demo = snapshot["demo"]
    return {
        "mode": "DEMO MODE",
        "sessions": 1 if snapshot["simulation"]["running"] else 0,
        "drowsiness_alerts": snapshot["drowsiness"]["drowsiness_alert_count"],
        "blinks": snapshot["drowsiness"]["blink_count"],
        "driver_status": (
            snapshot["drowsiness"]["status"]
            if snapshot["drowsiness"]["camera_connected"]
            else demo["driver_status"]
        ),
        "road_risk": demo["risk"],
        "camera_status": snapshot["camera"]["status"],
        "sensor_status": snapshot["sensor"].get("source", "NOT CONNECTED"),
        "active_modules": 3 if snapshot["simulation"]["running"] else 0,
        "alerts": len(demo["alerts"]),
        "recent_events": demo["history"][-5:],
    }


@router.get("/api/health")
async def api_health(request: Request):
    return {
        "status": "ok",
        "database": "connected",
        "mode": "LAPTOP_SIMULATION",
        "simulation_enabled": request.app.state.simulation.status()["running"],
    }


@router.post("/api/modules/m4/manual-blink")
async def manual_blink(request: Request, settings: ManualBlinkInput):
    return request.app.state.drowsiness.set_manual_blink_test(settings.enabled)


@router.post("/api/modules/m4/volume")
async def alarm_volume(request: Request, settings: VolumeInput):
    actual = request.app.state.drowsiness.alarm.set_volume(settings.volume)
    return {"volume": actual}


@router.post("/api/privacy/config")
async def privacy_config(request: Request, settings: PrivacyInput):
    return request.app.state.privacy.configure(settings.retention_hours)


@router.post("/api/privacy/delete")
async def privacy_delete(request: Request):
    return request.app.state.privacy.delete_metadata(request.app.state.runtime)
