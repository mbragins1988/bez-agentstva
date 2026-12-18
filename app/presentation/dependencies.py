from collections.abc import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases import CreateOrderUseCase, GetServicesUseCase
from app.infrastructure.database import async_session_factory
from app.infrastructure.email_sender import SmtpEmailSender
from app.infrastructure.repositories import (
    PostgresOrderRepository,
    PostgresServiceRepository,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


def get_services_use_case(
    session: AsyncSession = Depends(get_db_session),
) -> GetServicesUseCase:
    service_repo = PostgresServiceRepository(session)
    return GetServicesUseCase(service_repo=service_repo)


def get_create_order_use_case(
    session: AsyncSession = Depends(get_db_session),
) -> CreateOrderUseCase:
    service_repo = PostgresServiceRepository(session)
    order_repo = PostgresOrderRepository(session)
    email_sender = SmtpEmailSender()
    return CreateOrderUseCase(
        service_repo=service_repo,
        order_repo=order_repo,
        email_sender=email_sender,
    )
