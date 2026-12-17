import pandas as pd


def transform_data(data):

    # TODO 1: Ubah data menjadi DataFrame
    df = pd.DataFrame(data)

    # TODO 2: Validasi required columns
    required_columns = ["id", "name", "username", "email"]
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Kolom wajib tidak ditemukan: {missing_cols}")

    # TODO 3: Validasi data types
    if not pd.api.types.is_integer_dtype(df["id"]):
        raise TypeError("Kolom 'id' harus bertipe integer")
    
    for col in ["name", "username", "email"]:
        if not pd.api.types.is_string_dtype(df[col]):
            raise TypeError(f"Kolom '{col}' harus bertipe string")

    # TODO 4: Periksa null values
    if df[required_columns].isnull().any().any():
        raise ValueError("Terdapat nilai null/kosong pada kolom wajib")

    # TODO 5: Periksa duplicate user_id
    if df["id"].duplicated().any():
        raise ValueError("Terdapat data duplikat pada kolom 'id'")

    # TODO 6: Pilih kolom:
    # id, name, username, email
    df = df[required_columns]

    # TODO 7: Rename id menjadi user_id
    df = df.rename(columns={"id": "user_id"})

    # TODO 8: Return DataFrame
    return df