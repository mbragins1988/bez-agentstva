from dataclasses import dataclass
from app.domain.entities import DealType


@dataclass
class CreateOrderDTO:
    """Данные, которые пользователь заполнил в конструкторе на сайте."""
    deal_type: DealType
    address: str
    budget: int
    service_ids: list[int]
    client_name: str
    client_phone: str
    client_email: str
