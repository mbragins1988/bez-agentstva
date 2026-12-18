from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from app.domain.entities import DealType


class ServiceResponse(BaseModel):
    id: int
    title: str
    price: int


class CreateOrderRequest(BaseModel):
    deal_type: DealType
    address: str = Field(min_length=2, max_length=500)
    budget: int = Field(gt=0)
    service_ids: list[int] = Field(default_factory=list)
    client_name: str = Field(min_length=2, max_length=255)
    client_phone: str = Field(min_length=5, max_length=50)
    client_email: EmailStr


class OrderResponse(BaseModel):
    id: int
    deal_type: DealType
    address: str
    budget: int
    client_name: str
    client_phone: str
    client_email: str
    services: list[ServiceResponse]
    total_price: int
    created_at: datetime
