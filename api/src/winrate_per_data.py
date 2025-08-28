from datetime import datetime

from db import get_match_by_id, get_player_by_puuid

def winrate_per_data(puuid: str, data_limite_str):
    data_limite = datetime.strptime(data_limite_str, "%Y-%m-%d")

    player = get_player_by_puuid(puuid)
    if not player:
        return None
    
    match_ids = player.get("matchIds", [])
    total = 0
    wins = 0

    for match_id in match_ids:
        match = get_match_by_id(match_id)