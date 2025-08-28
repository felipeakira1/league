import requests
import time
from config import API_URL, API_KEY

def riot_get(path: str, params: dict = {}) -> dict:
    url = f"{API_URL}{path}"
    all_params = {**params, "api_key": API_KEY}
    response = requests.get(url, params=all_params)
    time.sleep(1)
    response.raise_for_status()
    return response.json()

def get_match_ids_by_puuid(puuid: str, start = 0, count = 1) -> list[str]:
    print(puuid)
    params = {
        "start": start,
        "count": count,
    }
    path = f"/lol/match/v5/matches/by-puuid/{puuid}/ids"
    return riot_get(path, params)

def get_match_data(match_id: str) -> dict:
    path = f"/lol/match/v5/matches/{match_id}"
    return riot_get(path)