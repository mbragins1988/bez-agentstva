import logging
from email.message import EmailMessage
import aiosmtplib
import httpx
from app.domain.entities import Order
from app.infrastructure.config import settings

logger = logging.getLogger(__name__)

class SmtpEmailSender:
    async def send_new_order_notification(self, order: Order) -> None:
        services_text = "\n".join(
            f"- {s.title}: {s.price} ₽" for s in order.services
        ) or "Услуги не выбраны"

        body = (
            f"🔔 Новая заявка №{order.id} («Без Агентства»)\n\n"
            f"• Тип сделки: {order.deal_type}\n"
            f"• Адрес/район: {order.address}\n"
            f"• Бюджет: {order.budget:,} ₽\n\n".replace(",", " ")
            + f"Выбранные услуги:\n{services_text}\n\n"
            + f"💰 Итоговая стоимость: {order.total_price:,} ₽\n\n".replace(",", " ")
            + f"👤 Клиент: {order.client_name}\n"
            + f"📞 Телефон: {order.client_phone}\n"
            + f"✉️ Email: {order.client_email}"
        )

        # 1. Отправка на несколько Email через запятую
        if settings.SMTP_USER and settings.SMTP_PASS:
            try:
                recipients = [
                    email.strip()
                    for email in settings.OWNER_EMAIL.split(",")
                    if email.strip()
                ]
                msg = EmailMessage()
                msg["From"] = settings.SMTP_USER
                msg["To"] = ", ".join(recipients)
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
            except Exception as exc:
                logger.exception("Ошибка отправки Email: %s", exc)

         # 2. Отправка уведомления в MAX по user_id
        if settings.MAX_BOT_TOKEN and settings.OWNER_MAX_CHAT_ID:
            user_ids = [
                uid.strip()
                for uid in settings.OWNER_MAX_CHAT_ID.split(",")
                if uid.strip()
            ]
            async with httpx.AsyncClient(verify=False) as client:
                for uid in user_ids:
                    try:
                        resp = await client.post(
                            "https://platform-api.max.ru/messages",
                            params={"user_id": int(uid)},
                            headers={"Authorization": settings.MAX_BOT_TOKEN},
                            json={"text": body},
                            timeout=10,
                        )
                        if resp.is_error:
                            logger.error("MAX API ответил %s: %s", resp.status_code, resp.text)
                        resp.raise_for_status()
                    except Exception as exc:
                        logger.exception("Ошибка отправки в MAX (user_id=%s): %s", uid, exc)
