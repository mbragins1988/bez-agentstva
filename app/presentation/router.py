from fastapi import APIRouter, Depends, status
from app.application.dto import CreateOrderDTO
from app.application.use_cases import CreateOrderUseCase, GetServicesUseCase
from app.presentation.dependencies import (
    get_create_order_use_case,
    get_services_use_case,
)
from app.presentation.schemas import (
    CreateOrderRequest,
    OrderResponse,
    ServiceResponse,
)

router = APIRouter(prefix="/api", tags=["Конструктор услуг"])


@router.get("/services", response_model=list[ServiceResponse])
async def get_services(
    use_case: GetServicesUseCase = Depends(get_services_use_case),
):
    return await use_case.execute()


@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    request: CreateOrderRequest,
    use_case: CreateOrderUseCase = Depends(get_create_order_use_case),
):
    dto = CreateOrderDTO(
        deal_type=request.deal_type,
        address=request.address,
        budget=request.budget,
        service_ids=request.service_ids,
        client_name=request.client_name,
        client_phone=request.client_phone,
        client_email=request.client_email,
    )
    return await use_case.execute(dto)
