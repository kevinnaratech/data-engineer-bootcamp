from airflow.sdk import dag, task
import pendulum


@dag(
    dag_id="etl_first_dag",
    schedule=None,
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    tags=["learning", "etl"],
)
def etl_pipeline():

    @task
    def extract():
        data = ["Andi", "Budi", "Citra"]
        print("Extracting data...")
        return data

    @task
    def transform(data):
        transformed_data = [name.upper() for name in data]
        print("Transforming data...")
        return transformed_data

    @task
    def load(data):
        print("Loading data...")
        print(data)

    raw_data = extract()
    transformed_data = transform(raw_data)
    load(transformed_data)


etl_pipeline()
