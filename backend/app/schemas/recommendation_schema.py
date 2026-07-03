from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RecommendationBase(BaseModel):
    category: str
    title: str
    description: str
    priority: str = "medium"


class RecommendationCreate(RecommendationBase):
    pass


class RecommendationRead(RecommendationBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
