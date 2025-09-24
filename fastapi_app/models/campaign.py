from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

class CampaignObjective(str, Enum):
    REACH = "reach"
    AWARENESS = "awareness"
    TRAFFIC = "traffic"
    ENGAGEMENT = "engagement"
    CONVERSIONS = "conversions"
    LEAD_GENERATION = "lead_generation"

class CampaignStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    DRAFT = "draft"

class CampaignMetrics(BaseModel):
    impressions: Optional[int] = 0
    cpm: Optional[float] = 0.0
    views_100: Optional[int] = 0
    cpv: Optional[float] = 0.0
    clicks: Optional[int] = 0
    ctr: Optional[float] = 0.0
    spend: Optional[float] = 0.0
    conversions: Optional[int] = 0
    cost_per_conversion: Optional[float] = 0.0

class Creative(BaseModel):
    id: str
    name: str
    type: str  # video, image, carousel, etc.
    url: Optional[str] = None
    metrics: CampaignMetrics
    performance_score: Optional[float] = None

class Campaign(BaseModel):
    id: str
    name: str
    client: str
    objective: CampaignObjective
    status: CampaignStatus
    start_date: date
    end_date: Optional[date] = None
    budget: Optional[float] = None
    creatives: List[Creative] = []
    metrics: CampaignMetrics
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class CampaignAnalysis(BaseModel):
    campaign: Campaign
    best_performing_creatives: List[Creative]
    worst_performing_creatives: List[Creative]
    insights: List[str]
    recommendations: List[str]
    period_comparison: Optional[Dict[str, Any]] = None

class CampaignFilter(BaseModel):
    client: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    objective: Optional[CampaignObjective] = None
    status: Optional[CampaignStatus] = None
    min_budget: Optional[float] = None
    max_budget: Optional[float] = None