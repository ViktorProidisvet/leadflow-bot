from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.config import ADMIN_ID, STATUSES
from bot.database import db
from bot.keyboards.inline import admin_status_keyboard

router = Router()


def is_admin(user_id: int | None) -> bool:
    return bool(user_id and user_id == ADMIN_ID)


@router.message(Command("leads"))
async def cmd_leads(message: Message) -> None:
    if not is_admin(message.from_user and message.from_user.id):
        await message.answer("Эта команда только для администратора.")
        return

    leads = await db.get_recent_leads()

    if not leads:
        await message.answer("Заявок пока нет.")
        return

    lines = ["📋 <b>Последние заявки:</b>\n"]
    for lead in leads:
        status_label = STATUSES.get(lead["status"], lead["status"])
        lines.append(
            f"#{lead['id']} · {lead['service']}\n"
            f"{lead['name']} · {lead['phone']}\n"
            f"{status_label}\n"
        )

    await message.answer("\n".join(lines))


@router.callback_query(F.data.startswith("status:"))
async def change_status(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    _, lead_id_str, status_key = callback.data.split(":", 2)
    lead_id = int(lead_id_str)

    if status_key not in STATUSES:
        await callback.answer("Неизвестный статус", show_alert=True)
        return

    await db.update_lead_status(lead_id, status_key)
    lead = await db.get_lead(lead_id)

    if not lead or not callback.message:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    status_label = STATUSES[status_key]
    await callback.message.edit_text(
        f"📩 <b>Заявка #{lead_id}</b>\n\n"
        f"Услуга: {lead['service']}\n"
        f"Имя: {lead['name']}\n"
        f"Телефон: {lead['phone']}\n"
        f"Комментарий: {lead['comment'] or '—'}\n"
        f"Статус: {status_label}",
        reply_markup=admin_status_keyboard(lead_id),
    )
    await callback.answer("Статус обновлён")
