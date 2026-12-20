import aiosqlite

from config import DB_NAME


async def init_db():
    """
    Создает таблицу weather_history при запуске сервера, если её ещё нет
    """

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS weather_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                temperature REAL,
                description TEXT,
                wind_speed REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def save_weather_to_db(city, temp, description, wind):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO weather_history (city, temperature, description, wind_speed)
            VALUES (?, ?, ?, ?)
        """, (city, temp, description, wind))
        await db.commit()


async def get_weather_history():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, city, temperature, description, wind_speed, created_at
            FROM weather_history ORDER BY id DESC
        """) as cursor:
            return [dict(row) for row in await cursor.fetchall()]


async def delete_city_history(city):
    async with aiosqlite.connect(DB_NAME) as db:
        # Встроенный LOWER в SQLite не меняет регистр кириллицы.
        await db.create_function("LOWER", 1, str.casefold)
        cursor = await db.execute(
            "DELETE FROM weather_history WHERE LOWER(city) = LOWER(?)", (city,)
        )
        await db.commit()
        return cursor.rowcount
