from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert


def load_data(df, engine):
    if df.empty:
        print("No data to load.")
        return

    records = df.to_dict(orient="records")

    metadata = MetaData()

    dim_users = Table(
        "dim_users",
        metadata,
        autoload_with=engine
    )

    stmt = insert(dim_users).values(records)

    upsert_stmt = stmt.on_conflict_do_update(
        index_elements=["user_id"],
        set_={
            "name": stmt.excluded.name,
            "username": stmt.excluded.username,
            "email": stmt.excluded.email
        }
    )

    with engine.begin() as connection:
        connection.execute(upsert_stmt)

    print(f"Successfully upserted {len(records)} users.")
