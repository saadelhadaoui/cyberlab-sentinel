from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(
        ...,
        description="Unique username",
        examples=["analyst_john"],
        min_length=3,
        max_length=80,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    email: EmailStr = Field(
        ...,
        description="Email address",
        examples=["john.doe@company.com"],
    )
    role: str = Field(
        default="analyst",
        description="User role",
        examples=["analyst", "admin", "viewer"],
        pattern=r"^(analyst|admin|viewer)$",
    )
    is_active: bool = Field(
        default=True,
        description="Whether the user account is active",
        examples=[True],
    )


class UserCreate(UserBase):
    password: str = Field(
        ...,
        description="Password (min 8 characters)",
        examples=["SecurePass123!"],
        min_length=8,
        max_length=128,
    )


class UserRead(UserBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
