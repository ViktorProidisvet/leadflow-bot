from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.config import SERVICES, STATUSES


def services_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=title, callback_data=f"service:{key}")]
        for key, title in SERVICES.items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def skip_comment_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Пропустить", callback_data="skip_comment")]
        ]
    )


def admin_status_keyboard(lead_id: int) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=label,
                callback_data=f"status:{lead_id}:{status_key}",
            )
        ]
        for status_key, label in STATUSES.items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
