def extract():
    print("Extracting data...")
    return ["Andi", "Budi", "Citra"]


def transform(data):
    print("Transforming data...")
    return [name.upper() for name in data]


def load(data):
    print("Loading data...")
    print(data)

def run_pipeline():
    try:
        raw_data = extract()

        transformed_data = transform(raw_data)

        load(transformed_data)
    except Exception as err:
        print(f"Pipeline gagal dijalankan: {err}")

run_pipeline()