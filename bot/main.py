import asyncio
import logging
import httpx
from maxapi import Bot, Dispatcher, F
from maxapi.context import MemoryContext, State, StatesGroup
from maxapi.types import BotStarted, CallbackButton, MessageCreated
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder

from config import bot_settings

logging.basicConfig(level=logging.INFO)

bot = Bot(token=bot_settings.MAX_BOT_TOKEN)
dp = Dispatcher()


class OrderForm(StatesGroup):
    deal_type = State()
    address = State()
    budget = State()
    services = State()
    client_name = State()
    client_phone = State()
    client_email = State()


DEAL_LABELS = {
    "sale": "Продажа",
    "purchase": "Покупка",
    "rent": "Аренда",
}


async def fetch_services() -> list[dict]:
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{bot_settings.BACKEND_URL}/api/services", timeout=10)
        resp.raise_for_status()
        return resp.json()


async def submit_order(payload: dict) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{bot_settings.BACKEND_URL}/api/orders",
            json=payload,
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()


def build_deal_keyboard():
    kb = InlineKeyboardBuilder()
    kb.row(
        CallbackButton(text="🏠 Продажа", payload="deal:sale"),
        CallbackButton(text="🔑 Покупка", payload="deal:purchase"),
        CallbackButton(text="📋 Аренда", payload="deal:rent"),
    )
    return kb.as_markup()


def build_services_keyboard(services: list[dict], selected_ids: list[int]):
    kb = InlineKeyboardBuilder()
    total = 0
    for s in services:
        is_checked = s["id"] in selected_ids
        if is_checked:
            total += s["price"]
        mark = "✅" if is_checked else "⬜"
        kb.row(
            CallbackButton(
                text=f"{mark} {s['title']} ({s['price']} ₽)",
                payload=f"srv:{s['id']}",
            )
        )
    kb.row(
        CallbackButton(
            text=f"➡️ Готово (Итого: {total:,} ₽)".replace(",", " "),
            payload="srv_done",
        )
    )
    return kb.as_markup()


@dp.bot_started()
async def on_bot_started(event: BotStarted, context: MemoryContext):
    await context.clear()
    await context.set_state(OrderForm.deal_type)
    await event.bot.send_message(
        chat_id=event.chat_id,
        text=(
            "👋 Добро пожаловать в сервис «Без Агентства»!\n\n"
            "Соберите свой пакет риелторских услуг и получите живого консультанта за час.\n"
            "Шаг 1 из 7. Выберите тип сделки:"
        ),
        attachments=[build_deal_keyboard()],
    )


@dp.message_created(F.message.body.text == "/start")
async def cmd_start(event: MessageCreated, context: MemoryContext):
    await context.clear()
    await context.set_state(OrderForm.deal_type)
    await event.message.answer(
        text="🏠 Начнём сборку пакета услуг!\nШаг 1 из 7. Выберите тип сделки:",
        attachments=[build_deal_keyboard()],
    )


@dp.message_callback(F.callback.payload.startswith("deal:"))
async def process_deal_type(event, context: MemoryContext):
    deal_type = event.callback.payload.split(":")[1]
    await context.update_data(deal_type=deal_type)
    await context.set_state(OrderForm.address)
    await event.message.answer(
        text=f"Выбрано: {DEAL_LABELS[deal_type]}.\n\nШаг 2 из 7. Укажите адрес или район объекта:"
    )


@dp.message_created(OrderForm.address)
async def process_address(event: MessageCreated, context: MemoryContext):
    address = (event.message.body.text or "").strip()
    if len(address) < 2:
        await event.message.answer("Пожалуйста, введите корректный адрес или район (минимум 2 символа):")
        return
    await context.update_data(address=address)
    await context.set_state(OrderForm.budget)
    await event.message.answer("Шаг 3 из 7. Укажите ваш бюджет в рублях (только число, например: 5000000):")


@dp.message_created(OrderForm.budget)
async def process_budget(event: MessageCreated, context: MemoryContext):
    raw_budget = (event.message.body.text or "").replace(" ", "").strip()
    if not raw_budget.isdigit() or int(raw_budget) <= 0:
        await event.message.answer("Введите положительное число без букв и символов (например: 4500000):")
        return

    try:
        services = await fetch_services()
    except Exception as exc:
        logging.exception("Ошибка загрузки услуг из FastAPI: %s", exc)
        await event.message.answer("Не удалось загрузить каталог услуг с сервера. Попробуйте позже (/start).")
        return

    await context.update_data(budget=int(raw_budget), services=services, selected_ids=[])
    await context.set_state(OrderForm.services)
    await event.message.answer(
        text="Шаг 4 из 7. Отметьте нужные услуги в чек-листе и нажмите «Готово»:",
        attachments=[build_services_keyboard(services, [])],
    )


@dp.message_callback(F.callback.payload.startswith("srv:"))
async def toggle_service(event, context: MemoryContext):
    service_id = int(event.callback.payload.split(":")[1])
    data = await context.get_data()
    services = data.get("services", [])
    selected_ids = list(data.get("selected_ids", []))

    if service_id in selected_ids:
        selected_ids.remove(service_id)
    else:
        selected_ids.append(service_id)

    await context.update_data(selected_ids=selected_ids)
    await event.message.edit(
        text="Шаг 4 из 7. Отметьте нужные услуги в чек-листе и нажмите «Готово»:",
        attachments=[build_services_keyboard(services, selected_ids)],
    )


@dp.message_callback(F.callback.payload == "srv_done")
async def finish_services(event, context: MemoryContext):
    await context.set_state(OrderForm.client_name)
    await event.message.answer("Шаг 5 из 7. Как к вам обращаться? Введите ваше имя:")


@dp.message_created(OrderForm.client_name)
async def process_name(event: MessageCreated, context: MemoryContext):
    name = (event.message.body.text or "").strip()
    if len(name) < 2:
        await event.message.answer("Введите имя (минимум 2 символа):")
        return
    await context.update_data(client_name=name)
    await context.set_state(OrderForm.client_phone)
    await event.message.answer("Шаг 6 из 7. Укажите ваш номер телефона для связи:")


@dp.message_created(OrderForm.client_phone)
async def process_phone(event: MessageCreated, context: MemoryContext):
    phone = (event.message.body.text or "").strip()
    if len(phone) < 5:
        await event.message.answer("Введите корректный номер телефона:")
        return
    await context.update_data(client_phone=phone)
    await context.set_state(OrderForm.client_email)
    await event.message.answer("Шаг 7 из 7. Укажите ваш E-mail:")


@dp.message_created(OrderForm.client_email)
async def process_email(event: MessageCreated, context: MemoryContext):
    email = (event.message.body.text or "").strip()
    if "@" not in email or "." not in email:
        await event.message.answer("Введите корректный E-mail (например: ivan@mail.ru):")
        return

    data = await context.get_data()
    payload = {
        "deal_type": data["deal_type"],
        "address": data["address"],
        "budget": data["budget"],
        "service_ids": data.get("selected_ids", []),
        "client_name": data["client_name"],
        "client_phone": data["client_phone"],
        "client_email": email,
    }

    try:
        order = await submit_order(payload)
    except Exception as exc:
        logging.exception("Ошибка сохранения заявки в FastAPI: %s", exc)
        await event.message.answer("Произошла ошибка при оформлении заявки. Попробуйте снова через /start.")
        return

    await context.clear()
    await event.message.answer(
        f"✅ Заявка №{order['id']} успешно принята!\n\n"
        f"• Тип сделки: {DEAL_LABELS.get(order['deal_type'], order['deal_type'])}\n"
        f"• Адрес/район: {order['address']}\n"
        f"• Итоговая стоимость пакета: {order['total_price']:,} ₽\n\n".replace(",", " ")
        + "Живой консультант свяжется с вами в течение часа. Чтобы собрать новый пакет, отправьте /start."
    )


async def main():
    if not bot_settings.MAX_BOT_TOKEN:
        raise RuntimeError("Не задан MAX_BOT_TOKEN в файле .env")
    await dp.start_polling(bot)

    @dp.message_created(F.message.body.text == "/admin")
    async def cmd_admin(event: MessageCreated):
        await event.message.answer(
            f"Ваш ID пользователя для уведомлений:\n`{event.message.sender.user_id}`\n\n"
            "Передайте это число разработчику для добавления в .env"
        )


if __name__ == "__main__":
    asyncio.run(main())
