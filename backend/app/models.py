"""
Pydantic models for the Store Intelligence event schema.
Covers all event types: entry, exit, zone interactions, queue events.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────

class EventType(str, Enum):
    ENTRY = "entry"
    EXIT = "exit"
    ZONE_ENTERED = "zone_entered"
    ZONE_EXITED = "zone_exited"
    QUEUE_COMPLETED = "queue_completed"
    QUEUE_ABANDONED = "queue_abandoned"


class ZoneType(str, Enum):
    SHELF = "SHELF"
    DISPLAY = "DISPLAY"
    BILLING = "BILLING"
    ENTRANCE = "ENTRANCE"
    EXIT = "EXIT"


class GenderPred(str, Enum):
    MALE = "M"
    FEMALE = "F"
    UNKNOWN = "U"


class AgeBucket(str, Enum):
    UNDER_18 = "0-17"
    YOUNG_ADULT = "18-24"
    ADULT = "25-34"
    MIDDLE = "35-44"
    SENIOR = "45-54"
    ELDER = "55+"


# ── Base Event ─────────────────────────────────────────────────────────

class BaseEvent(BaseModel):
    event_type: EventType


# ── Entry / Exit Events ───────────────────────────────────────────────

class EntryExitEvent(BaseEvent):
    id_token: str
    store_code: str
    camera_id: str
    event_timestamp: datetime
    is_staff: bool = False
    gender_pred: Optional[GenderPred] = None
    age_pred: Optional[int] = None
    age_bucket: Optional[str] = None
    is_face_hidden: bool = False
    group_id: Optional[str] = None
    group_size: Optional[int] = None


# ── Zone Events ────────────────────────────────────────────────────────

class ZoneEvent(BaseEvent):
    track_id: int
    store_id: str
    camera_id: str
    zone_id: str
    zone_name: str
    zone_type: ZoneType
    is_revenue_zone: str = "No"
    event_time: datetime
    zone_hotspot_x: float
    zone_hotspot_y: float
    gender: Optional[GenderPred] = None
    age: Optional[int] = None
    age_bucket: Optional[str] = None


# ── Queue Events ───────────────────────────────────────────────────────

class QueueEvent(BaseEvent):
    queue_event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    track_id: int
    store_id: str
    camera_id: str
    zone_id: str
    zone_name: str
    zone_type: ZoneType = ZoneType.BILLING
    is_revenue_zone: str = "Yes"
    queue_join_ts: datetime
    queue_served_ts: Optional[datetime] = None
    queue_exit_ts: Optional[datetime] = None
    wait_seconds: int = 0
    queue_position_at_join: int = 1
    abandoned: bool = False
    zone_hotspot_x: float = 0
    zone_hotspot_y: float = 0
    gender: Optional[GenderPred] = None
    age: Optional[int] = None
    age_bucket: Optional[str] = None


# ── POS Transaction ───────────────────────────────────────────────────

class POSTransaction(BaseModel):
    order_id: int
    order_date: str
    order_time: str
    store_id: str
    product_id: int
    brand_name: str
    total_amount: float


# ── API Response Models ───────────────────────────────────────────────

class FootfallResponse(BaseModel):
    total_entries: int
    total_exits: int
    current_occupancy: int
    hourly_breakdown: list[dict]
    staff_count: int
    visitor_count: int


class DwellTimeResponse(BaseModel):
    zone_stats: list[dict]
    average_dwell_seconds: float
    max_dwell_seconds: float
    min_dwell_seconds: float


class ConversionFunnelResponse(BaseModel):
    total_entries: int
    browsed_zones: int
    reached_queue: int
    completed_purchase: int
    conversion_rate: float
    funnel_stages: list[dict]


class QueueAnalyticsResponse(BaseModel):
    total_queue_events: int
    avg_wait_seconds: float
    max_wait_seconds: int
    abandonment_rate: float
    queue_events: list[dict]


class DemographicsResponse(BaseModel):
    gender_distribution: dict
    age_distribution: dict
    total_visitors: int


class HeatmapResponse(BaseModel):
    zones: list[dict]
    max_density: float


class AnomalyResponse(BaseModel):
    anomalies: list[dict]
    total_count: int
    severity_breakdown: dict


class POSCorrelationResponse(BaseModel):
    total_transactions: int
    total_revenue: float
    avg_basket_size: float
    brand_breakdown: list[dict]
    hourly_revenue: list[dict]
    conversion_rate: float


class DashboardSummary(BaseModel):
    footfall: dict
    conversion: dict
    queue: dict
    demographics: dict
    anomaly_count: int
    revenue: dict
    top_zones: list[dict]
    recent_events: list[dict]
