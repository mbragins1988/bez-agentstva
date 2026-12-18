from typing import Protocol
from app.domain.entities import Order, RealtorService


class IServiceRepository(Protocol):
    """Интерфейс для получения услуг из любого хранилища."""
    async def get_all(self) -> list[RealtorService]:
        ...

    async def get_by_ids(self, service_ids: list[int]) -> list[RealtorService]:
        ...


class IOrderRepository(Protocol):
    """Интерфейс для сохранения заявки в любое хранилище."""
    async def create(self, order: Order) -> Order:
        ...


class IEmailSender(Protocol):
    """Интерфейс для отправки уведомления владельцу."""
    async def send_new_order_notification(self, order: Order) -> None:
        ...
