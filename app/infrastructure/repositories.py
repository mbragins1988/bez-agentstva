from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import DealType, Order, RealtorService
from app.infrastructure.models import OrderORM, ServiceORM

class PostgresServiceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[RealtorService]:
        stmt = select(ServiceORM).order_by(ServiceORM.id)
        result = await self.session.scalars(stmt)
        return [
            RealtorService(id=s.id, title=s.title, price=s.price)
            for s in result.all()
        ]

    async def get_by_ids(self, service_ids: list[int]) -> list[RealtorService]:
        if not service_ids:
            return []
        stmt = select(ServiceORM).where(ServiceORM.id.in_(service_ids))
        result = await self.session.scalars(stmt)
        return [
            RealtorService(id=s.id, title=s.title, price=s.price)
            for s in result.all()
        ]

class PostgresOrderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, order: Order) -> Order:
        service_ids = [s.id for s in order.services if s.id is not None]
        services_orm = []
        if service_ids:
            stmt = select(ServiceORM).where(ServiceORM.id.in_(service_ids))
            services_orm = list((await self.session.scalars(stmt)).all())

        order_orm = OrderORM(
            deal_type=order.deal_type.value,
            address=order.address,
            budget=order.budget,
            client_name=order.client_name,
            client_phone=order.client_phone,
            client_email=order.client_email,
            total_price=order.total_price,
            services=services_orm,
        )
        self.session.add(order_orm)
        await self.session.commit()
        await self.session.refresh(order_orm)

        return Order(
            id=order_orm.id,
            deal_type=DealType(order_orm.deal_type),
            address=order_orm.address,
            budget=order_orm.budget,
            client_name=order_orm.client_name,
            client_phone=order_orm.client_phone,
            client_email=order_orm.client_email,
            services=[
                RealtorService(id=s.id, title=s.title, price=s.price)
                for s in order_orm.services
            ],
            created_at=order_orm.created_at,
        )
