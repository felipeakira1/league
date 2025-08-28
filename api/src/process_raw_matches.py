from db import get_all_raw_matches, save_match, match_exists
from datetime import datetime

def processar_match(match_data):
    match_id = match_data["metadata"]["matchId"]
    game_creation = match_data["info"]["gameCreation"]
    duration = match_data["info"]["gameDuration"]

    date = datetime.fromtimestamp(game_creation / 1000).isoformat()
    participants = match_data["info"]["participants"]

    team_a = []
    team_b = []

    for p in participants:
        player_info = {
            "puuid": p["puuid"],
            "name": p.get("riotIdGameName", "Desconhecido"),
            "champion": p["championName"],
            "lane": p.get("teamPosition", "UNSPECIFIED"),
            "level": p.get("champLevel", 0),
            "kda": [p["kills"], p["deaths"], p["assists"]],
            "cs": p.get("totalMinionsKilled", 0) + p.get("neutralMinionsKilled", 0),
            "gold": p.get("goldEarned", 0),
            "damage": p.get("totalDamageDealtToChampions", 0),
            "wardsPlaced": p.get("wardsPlaced", 0),
            "wardsKilled": p.get("wardsKilled", 0),
            "visionScore": p.get("visionScore", 0),
            "win": p["win"],

            # Feitiços
            "summonerSpells": [p.get("summoner1Id", 0), p.get("summoner2Id", 0)],

            # Itens
            "items": [
                p.get(f"item{i}", 0) for i in range(7)
            ],

            # Runas principais e secundárias
            "runes": {
                "primary": p.get("perks", {}).get("styles", [{}])[0].get("selections", []),
                "secondary": p.get("perks", {}).get("styles", [{}])[1].get("selections", []) if len(p.get("perks", {}).get("styles", [])) > 1 else [],
            }
        }

        if p["teamId"] == 100:
            team_a.append(player_info)
        else:
            team_b.append(player_info)

    team_a_won = team_a[0]["win"] if team_a else False

    return {
        "matchId": match_id,
        "date": date,
        "duration": duration,
        "teamA": team_a,
        "teamB": team_b,
        "teamAWon": team_a_won
    }


def processar_all_raw_matches(force: bool = False):
    raw_matches = get_all_raw_matches()
    print(f"[INFO] Total de partidas brutas: {len(raw_matches)}")

    count = 0

    for raw in raw_matches:
        match_id = raw["metadata"]["matchId"]

        if not force and match_exists(match_id):
            print(f"[SKIP] Match {match_id} já processada.")
            continue

        try:
            structured = processar_match(raw)
            save_match(structured, overwrite=force)
            count += 1
            print(f"[OK] Match {match_id} processada e salva.")
        except Exception as e:
            print(f"[ERRO] Falha ao processar match {match_id}: {e}")

        print(f"[INFO] Total de partidas processadas: {count}")