from sqlalchemy import text
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

def load_users_transaction(engine):
    query = text("""
        INSERT INTO dim_user (user_id, name, username, email)
        VALUES (:user_id, :name, :username, :email)
    """)
    try:
        with engine.begin() as connection:
            # TODO 1: Insert user pertama
            connection.execute(
            query,
                {
                    "user_id": 10,
                    "name": "Andi",
                    "username": "andi123",
                    "email": "andi@example.com"
                }
            )

            # TODO 2: Insert user kedua dengan duplicate user_id
            connection.execute(
                query,
                {
                    "user_id": 10,
                    "name": "Budi Santoso",
                    "username": "budisan",
                    "email": "budi@example.com",
                },
            )

        logging.info("Transaction berhasil.")

    except Exception:
        logging.exception("Transaction gagal.")
        raise