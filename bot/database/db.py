import aiosqlite

DB_PATH = "leads.db"


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                service TEXT NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                comment TEXT,
                status TEXT NOT NULL DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        await db.commit()


async def save_lead(
    user_id: int,
    username: str | None,
    service: str,
    name: str,
    phone: str,
    comment: str | None,
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO leads (user_id, username, service, name, phone, comment)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, username, service, name, phone, comment),
        )
        await db.commit()
        return cursor.lastrowid or 0


async def get_recent_leads(limit: int = 10) -> list[aiosqlite.Row]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT * FROM leads
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return await cursor.fetchall()


async def get_lead(lead_id: int) -> aiosqlite.Row | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
        return await cursor.fetchone()


async def update_lead_status(lead_id: int, status: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE leads SET status = ? WHERE id = ?",
            (status, lead_id),
        )
        await db.commit()
