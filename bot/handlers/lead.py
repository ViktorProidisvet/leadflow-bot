from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import ADMIN_ID, SERVICES, STATUSES
from bot.database import db
from bot.keyboards.inline import admin_status_keyboard, skip_comment_keyboard
from bot.states import LeadForm

router = Router()


@router.callback_query(F.data.startswith("service:"))
async def choose_service(callback: CallbackQuery, state: FSMContext) -> None:
    service_key = callback.data.split(":", 1)[1]
    service_title = SERVICES.get(service_key)

    if not service_title:
        await callback.answer("Неизвестная услуга", show_alert=True)
        return

    await state.update_data(service=service_title)
    await state.set_state(LeadForm.name)

    await callback.message.edit_text(f"Вы выбрали: <b>{service_title}</b>\n\nКак вас зовут?")
    await callback.answer()


@router.message(LeadForm.name)
async def process_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip() if message.text else ""

    if len(name) < 2:
        await message.answer("Имя слишком короткое. Введите имя ещё раз:")
        return

    await state.update_data(name=name)
    await state.set_state(LeadForm.phone)
    await message.answer("Отлично! Теперь отправьте номер телефона:")


@router.message(LeadForm.phone)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = message.text.strip() if message.text else ""
    digits = "".join(ch for ch in phone if ch.isdigit())

    if len(digits) < 10:
        await message.answer("Похоже, номер некорректный. Введите телефон ещё раз:")
        return

    await state.update_data(phone=phone)
    await state.set_state(LeadForm.comment)
    await message.answer(
        "Хотите добавить комментарий к заявке?\n"
        "Напишите текст или нажмите «Пропустить».",
        reply_markup=skip_comment_keyboard(),
    )


@router.callback_query(F.data == "skip_comment")
async def skip_comment(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    await callback.answer()
    await finish_lead(callback.message, state, bot, comment=None)


@router.message(LeadForm.comment)
async def process_comment(message: Message, state: FSMContext, bot: Bot) -> None:
    comment = message.text.strip() if message.text else None
    await finish_lead(message, state, bot, comment=comment)


async def finish_lead(
    message: Message,
    state: FSMContext,
    bot: Bot,
    comment: str | None,
) -> None:
    data = await state.get_data()
    user = message.from_user

    if not user:
        await message.answer("Ошибка: не удалось определить пользователя.")
        await state.clear()
        return

    lead_id = await db.save_lead(
        user_id=user.id,
        username=user.username,
        service=data["service"],
        name=data["name"],
        phone=data["phone"],
        comment=comment,
    )

    await state.clear()

    await message.answer(
        "✅ Заявка отправлена!\n\n"
        f"Услуга: {data['service']}\n"
        f"Имя: {data['name']}\n"
        f"Телефон: {data['phone']}\n"
        f"Комментарий: {comment or '—'}\n\n"
        "Мы свяжемся с вами в ближайшее время."
    )

    if ADMIN_ID:
        username = f"@{user.username}" if user.username else "без username"
        admin_text = (
            f"📩 <b>Новая заявка #{lead_id}</b>\n\n"
            f"Услуга: {data['service']}\n"
            f"Имя: {data['name']}\n"
            f"Телефон: {data['phone']}\n"
            f"Комментарий: {comment or '—'}\n"
            f"Клиент: {username} (id: {user.id})"
        )
        await bot.send_message(
            ADMIN_ID,
            admin_text,
            reply_markup=admin_status_keyboard(lead_id),
        )
