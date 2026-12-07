"""API sxemalari (Pydantic): kirish va chiqish."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, create_model

V_FIELDS = {f"V{i}": (float, Field(..., ge=-1000, le=1000)) for i in range(1, 29)}

Transaction = create_model(
    "Transaction",
    __config__=ConfigDict(extra="forbid"),
    Time=(float, Field(..., ge=0, le=172_800)),
    Amount=(float, Field(..., ge=0, le=1_000_000)),
    **V_FIELDS,
)


class Reason(BaseModel):
    feature: str
    impact: float


class Prediction(BaseModel):
    request_id: str
    probability: float
    decision: Literal["block", "approve"]
    threshold: float
    model_version: str
    reasons: list[Reason]


class BatchRequest(BaseModel):
    items: list[Transaction] = Field(min_length=1, max_length=100)


class BatchResponse(BaseModel):
    predictions: list[Prediction]
