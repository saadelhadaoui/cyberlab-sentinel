from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RecommendationBase(BaseModel):
    category: str = Field(
        ...,
        description="Recommendation category",
        examples=["ssh", "firewall", "updates", "permissions"],
        max_length=80,
    )
    title: str = Field(
        ...,
        description="Recommendation title",
        examples=["Disable SSH root login"],
        min_length=1,
        max_length=160,
    )
    description: str = Field(
        ...,
        description="Detailed description",
        examples=["Disable root SSH login to prevent brute-force attacks on the root account."],
    )
    priority: str = Field(
        default="medium",
        description="Priority level",
        examples=["high", "medium", "low"],
        pattern=r"^(high|medium|low)$",
    )


class RecommendationCreate(RecommendationBase):
    pass


class RecommendationRead(RecommendationBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
