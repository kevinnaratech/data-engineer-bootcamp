import requests


def extract_users(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.json()