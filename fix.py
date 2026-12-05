from database import engine
from sqlalchemy import text
import models

print("1. Удаляем старую таблицу...")
with engine.connect() as conn:
    conn.execute(text("DROP TABLE IF EXISTS tasks CASCADE;"))
    conn.execute(text("DROP TABLE IF EXISTS users CASCADE;"))
    conn.commit()

print("✅ Таблица удалена!")

print("2. Создаем новую таблицу...")
models.Base.metadata.create_all(bind=engine)
print("✅ Готово! Таблица создана с актуальными колонками.")