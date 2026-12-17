from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import column, table

dim_user = table(
    "dim_user",
    column("user_id"),
    column("name"),
    column("username"),
    column("email"),
)

def upsert_user(engine, user_data):
    # TODO 1: Buat PostgreSQL INSERT statement
    stmt = insert(dim_user).values(user_data)

    # TODO 2: Tambahkan ON CONFLICT berdasarkan user_id
    # TODO 3: Tentukan kolom yang harus di-update
    upsert_stmt = stmt.on_conflict_do_update(
        index_elements=[dim_user.c.user_id],
        set_={
            "name": stmt.excluded.name,
            "username": stmt.excluded.username,
            "email": stmt.excluded.email,
        },
    )

    # TODO 4: Eksekusi menggunakan transaction
    with engine.begin() as connection:
        connection.execute(upsert_stmt)