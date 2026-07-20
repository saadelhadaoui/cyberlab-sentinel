from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MachineBase(BaseModel):
    hostname: str = Field(
        ...,
        description="Unique hostname of the machine",
        examples=["lab-pc-01"],
        min_length=1,
        max_length=120,
    )
    ip_address: str = Field(
        ...,
        description="IP address (IPv4 or IPv6)",
        examples=["192.168.10.21"],
        pattern=r"^((\d{1,3}\.){3}\d{1,3}|([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4})$",
    )
    operating_system: str = Field(
        default="Linux",
        description="Operating system name and version",
        examples=["Ubuntu 22.04 LTS"],
        max_length=120,
    )
    owner: str | None = Field(
        default=None,
        description="Owner or responsible person",
        examples=["john.doe"],
        max_length=120,
    )
    status: str = Field(
        default="active",
        description="Current status of the machine",
        examples=["active", "inactive", "maintenance"],
        pattern=r"^(active|inactive|maintenance)$",
    )


class MachineCreate(MachineBase):
    pass


class MachineRead(MachineBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
