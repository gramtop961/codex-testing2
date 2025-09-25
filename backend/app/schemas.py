"""Pydantic schemas for the real estate commission service."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, validator


class AgentBase(BaseModel):
    name: str = Field(..., description="Display name of the agent")
    brokerage: Optional[str] = Field(
        None, description="Brokerage or team the agent belongs to"
    )
    commission_rate: float = Field(
        ..., ge=0, le=100, description="Default commission rate as a percentage"
    )

    @validator("commission_rate")
    def normalize_rate(cls, value: float) -> float:
        return round(value, 4)


class AgentCreate(AgentBase):
    pass


class Agent(AgentBase):
    id: int

    class Config:
        orm_mode = True


class TransactionBase(BaseModel):
    property_address: str = Field(..., description="Street address for the property")
    closing_date: date = Field(..., description="Date the transaction closed")
    sale_price: float = Field(..., gt=0, description="Closed sale price of the property")
    agent_id: int = Field(..., description="ID of the agent credited for the sale")
    commission_rate: Optional[float] = Field(
        None,
        ge=0,
        le=100,
        description="Optional override for commission percentage on this deal",
    )

    @validator("commission_rate")
    def normalize_tx_rate(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return value
        return round(value, 4)


class TransactionCreate(TransactionBase):
    pass


class Transaction(TransactionBase):
    id: int
    commission_amount: float = Field(..., ge=0)
    agent_name: str

    class Config:
        orm_mode = True


class SummaryRow(BaseModel):
    agent_id: int
    agent_name: str
    brokerage: Optional[str]
    total_sales: float = 0
    total_commission: float = 0
    transaction_count: int = 0


class SummaryReport(BaseModel):
    generated_on: date
    totals: list[SummaryRow]
    grand_total_sales: float
    grand_total_commission: float
