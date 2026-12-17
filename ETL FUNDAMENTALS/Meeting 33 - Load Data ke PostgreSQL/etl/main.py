from extract.extract_api import extract_api
from transform.transform_data import transform_data
from load.db_connection import get_engine
from load.load_data import load_data


def main():
    url = "https://jsonplaceholder.typicode.com/users"

    # Extract
    raw_data = extract_api(url)

    # Transform
    df = transform_data(raw_data)

    df.loc[df["user_id"] == 1, "email"] = "upsert-test@example.com"

    # Load
    engine = get_engine()
    load_data(df, engine)

    print(f"Pipeline completed: {len(df)} users processed.")


if __name__ == "__main__":
    main()
