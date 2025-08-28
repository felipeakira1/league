from collections import defaultdict
from db import get_all_players, get_matches_by_ids, update_player_lane_stats


def atualizar_lane_stats():
    players = get_all_players()

    for player in players:
        try:
            puuid = player["puuid"]
            match_ids = player.get("matchIds", [])
            if not match_ids:
                continue

            stats = defaultdict(lambda: {
                "totalMatches": 0,
                "wins": 0,
                "winRate": 0,
                "kills": 0,
                "deaths": 0,
                "assists": 0,
                "avgKda": 0,
                "matchIds": []
            })

            matches = get_matches_by_ids(match_ids)
            for match in matches:
                participants = match.get("teamA", []) + match.get("teamB", [])
                p = next((x for x in participants if x["puuid"] == puuid), None)
                if not p:
                    continue

                lane = p.get("lane", "UNKNOWN").upper()

                stats[lane]["totalMatches"] += 1
                stats[lane]["matchIds"].append(match["matchId"])
                if p.get("win"):
                    stats[lane]["wins"] += 1

                stats[lane]["kills"] += p["kda"][0]
                stats[lane]["deaths"] += p["kda"][1]
                stats[lane]["assists"] += p["kda"][2]
            
            resultado = {}
            for lane, data in stats.items():
                total = data["totalMatches"]
                deaths = max(data["deaths"], 1)
                resultado[lane] = {
                    "totalMatches": total,
                    "wins": data["wins"],
                    "winRate": round((data["wins"] / total) * 100, 2),
                    "kills": data["kills"],
                    "deaths": data["deaths"],
                    "assists": data["assists"],
                    "avgKda": round((data["kills"] + data["assists"]) / deaths, 2),
                    "matchIds": data["matchIds"]
                }
            
            update_player_lane_stats(puuid, resultado)
            print(f"[OK] laneStats atualizados para {player['name']}#{player['tag']}")
        except Exception as e:
            print(f"[ERRO] Erro ao processar jogador {player.get('name')}#{player.get('tag')}: {e}")
