from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class TicketCheckInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ticket_id: int = Field(gt=0)


class PasswordResetInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=64)
    reason: str = Field(min_length=5, max_length=200)


class CreateTicketInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requester: str = Field(min_length=3, max_length=64)
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=10, max_length=1000)
    priority: Literal["Low", "Medium", "High"] = "Medium"