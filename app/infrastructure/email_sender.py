from email.message import EmailMessage
import aiosmtplib
from app.domain.entities import Order
from app.infrastructure.config import settings

class SmtpEmailSender:
    async def send_new_order_notification(self, order: Order) -> None:
        services_text = "\n".join(
            f"- {s.title}: {s.price} ₽" for s in order.services
        ) or "Услуги не выбраны"

        body = (
            f"Новая заявка №{order.id}\n"
            f"Тип сделки: {order.deal_type}\n"
            f"Адрес/район: {order.address}\n"
            f"Бюджет: {order.budget} ₽\n\n"
            f"Выбранные услуги:\n{services_text}\n\n"
            f"Итоговая стоимость пакета: {order.total_price} ₽\n\n"
            f"Клиент: {order.client_name}\n"
            f"Телефон: {order.client_phone}\n"
            f"Email: {order.client_email}"
        )

        if not settings.SMTP_USER or not settings.SMTP_PASS:
            print("=== [EMAIL STUB] ===")
            print(f"To: {settings.OWNER_EMAIL} | Subject: Без агентства Новая заявка")
            print(body)
            print("====================")
            return

        msg = EmailMessage()
        msg["From"] = settings.SMTP_USER
        msg["To"] = settings.OWNER_EMAIL
        msg["Subject"] = "Без агентства Новая заявка"
        msg.set_content(body)

        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASS,
            use_tls=True,
        )
