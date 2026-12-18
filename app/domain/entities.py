from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


class DealType(StrEnum):
    """Тип сделки из Раздела 1 конструктора."""
    SALE = "sale"          # Продажа
    PURCHASE = "purchase"  # Покупка
    RENT = "rent"          # Аренда


@dataclass
class RealtorService:
    """Сущность отдельной риелторской услуги из чек-листа."""
    id: int | None
    title: str
    price: int


@dataclass
class Order:
    """Сущность заявки клиента с выбранным пакетом услуг."""
    deal_type: DealType
    address: str
    budget: int
    client_name: str
    client_phone: str
    client_email: str
    services: list[RealtorService] = field(default_factory=list)
    id: int | None = None
    created_at: datetime | None = None

    @property
    def total_price(self) -> int:
        """Бизнес-правило: итоговая стоимость равна сумме цен выбранных услуг."""
        return sum(service.price for service in self.services)
