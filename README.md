# LeadFlow Bot

Telegram-бот для сбора заявок от клиентов. Портфолио-проект.

## Возможности

- Выбор услуги через inline-кнопки
- FSM-форма: имя → телефон → комментарий
- Уведомление администратору о новой заявке
- Сохранение заявок в SQLite
- Смена статуса заявки (новая / в работе / закрыта)
- Команда `/leads` для админа

## Стек

Python 3.13 · aiogram 3 · aiosqlite · python-dotenv

## Быстрый старт

```bash
cd leadflow-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # вставь BOT_TOKEN и ADMIN_ID
python -m bot.main
```

## Команды бота

| Команда | Кто | Описание |
|---------|-----|----------|
| `/start` | все | Оставить заявку |
| `/help` | все | Справка |
| `/leads` | админ | Список последних заявок |

## Структура проекта

```
leadflow-bot/
├── bot/
│   ├── main.py           # точка входа
│   ├── config.py         # настройки из .env
│   ├── states.py         # FSM-состояния
│   ├── database/db.py    # SQLite
│   ├── handlers/         # обработчики команд
│   └── keyboards/        # inline-кнопки
├── .env.example
├── requirements.txt
└── README.md
```
