from __future__ import annotations

from pydantic import BaseModel


class CustomerSummary(BaseModel):
    customer_id: str
    display_name: str
    tier: str
    status: str


class OrderSummary(BaseModel):
    order_id: str
    customer_id: str
    status: str
    total_cents: int
    currency: str
    summary: str


class DocumentSummary(BaseModel):
    source_id: str
    title: str
    excerpt: str
