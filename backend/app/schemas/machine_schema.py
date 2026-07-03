from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MachineBase(BaseModel):
    hostname: str
    ip_address: str
    operating_system: str = "Linux"
    owner: str | None = None
    status: str = "active"


class MachineCreate(MachineBase):
    pass


class MachineRead(MachineBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
