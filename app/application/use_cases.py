from app.domain.entities import Order, RealtorService
from app.application.dto import CreateOrderDTO
from app.application.interfaces import (
    IEmailSender,
    IOrderRepository,
    IServiceRepository,
)


class GetServicesUseCase:
    """Сценарий 1: Получить весь чек-лист услуг для отображения на сайте."""
    def __init__(self, service_repo: IServiceRepository):
        self.service_repo = service_repo

    async def execute(self) -> list[RealtorService]:
        return await self.service_repo.get_all()


class CreateOrderUseCase:
    """Сценарий 2: Оформить заявку, посчитать сумму и уведомить владельца."""
    def __init__(
        self,
        service_repo: IServiceRepository,
        order_repo: IOrderRepository,
        email_sender: IEmailSender,
    ):
        # Внедряем зависимости снаружи (DI)
        self.service_repo = service_repo
        self.order_repo = order_repo
        self.email_sender = email_sender

    async def execute(self, data: CreateOrderDTO) -> Order:
        # 1. Достаем выбранные услуги из хранилища по их ID (защита от подмены цен)
        selected_services = await self.service_repo.get_by_ids(data.service_ids)

        # 2. Собираем чистую Domain-сущность заявки
        # (итоговая цена order.total_price посчитается внутри нее автоматически!)
        order = Order(
            deal_type=data.deal_type,
            address=data.address,
            budget=data.budget,
            client_name=data.client_name,
            client_phone=data.client_phone,
            client_email=data.client_email,
            services=selected_services,
        )

        # 3. Сохраняем заявку в базу через интерфейс репозитория
        saved_order = await self.order_repo.create(order)

        # 4. Отправляем уведомление на почту владельцу
        await self.email_sender.send_new_order_notification(saved_order)

        return saved_order
