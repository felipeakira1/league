
# Obter lista de todos os match_ids da collection
# Para cada mtch, obter o puuid
from config import FLEX_PLAYERS, FLEX_PUUIDS
from db import get_player_by_puuid, get_raw_match_ids, get_raw_match_by_id, update_flex_player_match

def save_match_ids_by_player():
    match_ids = get_raw_match_ids()

    for match_id in match_ids:
        match = get_raw_match_by_id(match_id)

        if not match:
            print(f"[WARN] Match {match_id} não encontrada no banco.")
            continue

        for p in match["info"]["participants"]:
            puuid = p["puuid"]

            if puuid in FLEX_PUUIDS:
                player = get_player_by_puuid(puuid)
                
                if player and match_id in player.get("matchIds", []):
                    print(f"[SKIP] Match {match_id} já existe para {p.get('riotIdGameName', 'Desconhecido')}")
                    continue

                update_flex_player_match(
                    puuid=p["puuid"],
                    name=p.get("riotIdGameName", "Desconhecido"),
                    tag=p.get("riotIdTagline", ""),
                    match_id=match["metadata"]["matchId"]
                )
                
                print(f"[OK] {p.get('riotIdGameName', 'Desconhecido')} atualizado com match {match_id}")