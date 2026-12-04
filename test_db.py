from sqlalchemy import text
from app.db.session import engine


try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database();")
        )

        print("Connected Database:", result.scalar())
        print("PostgreSQL Connection Successful!")

except Exception as error:
    print("Database Connection Failed!")
    print(error)