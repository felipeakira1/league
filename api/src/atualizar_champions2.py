from pymongo import UpdateOne
from db import bulk_update_champions, get_all_champions, get_all_matches, get_all_players_puuids, get_player_by_puuid, update_champion_stats_for_player
from config import FLEX_PUUIDS

from db import champions_collection  # Add this import to define champions_collection


def update_champions(match):
    operations = []

    for team in ["teamA", "teamB"]:
        for p in match[team]:
            puuid = p["puuid"]

            if puuid not in FLEX_PUUIDS:
                continue
            
            match_id = match["matchId"]
            if champions_collection.find_one({f"players.{puuid}.matchIds": match_id}):
                print(f"[SKIP] Match {match_id} já processada")
                continue

            champ = p["champion"]
            lane = p.get("lane", "").upper()
            name = p["name"]
            win = p["win"]
            kills, deaths, assists = p["kda"]
            cs = p.get("cs", 0)
            gold = p.get("gold", 0)
            vision = p.get("visionScore", 0)
            duration = match["duration"]

            operations.append(UpdateOne(
                {"champion": champ},
                {
                    "$inc": {
                        "totalMatches": 1,
                        "wins": int(win),
                        "losses": int(not win),
                        "totalDuration": duration,
                        "totalCS": cs,
                        "totalGold": gold,
                        "totalVision": vision,
                        "kda.kills": kills,
                        "kda.deaths": deaths,
                        "kda.assists": assists,

                        f"lanes.{lane}.totalMatches": 1,
                        f"lanes.{lane}.wins": int(win),
                        f"lanes.{lane}.losses": int(not win),
                        f"lanes.{lane}.kda.kills": kills,
                        f"lanes.{lane}.kda.deaths": deaths,
                        f"lanes.{lane}.kda.assists": assists,

                        f"players.{puuid}.totalMatches": 1,
                        f"players.{puuid}.wins": int(win),
                        f"players.{puuid}.losses": int(not win),
                        f"players.{puuid}.totalDuration": duration,
                        f"players.{puuid}.totalCS": cs,
                        f"players.{puuid}.totalGold": gold,
                        f"players.{puuid}.totalVision": vision,
                        f"players.{puuid}.kda.kills": kills,
                        f"players.{puuid}.kda.deaths": deaths,
                        f"players.{puuid}.kda.assists": assists,

                        f"players.{puuid}.lanes.{lane}.totalMatches": 1,
                        f"players.{puuid}.lanes.{lane}.wins": int(win),
                        f"players.{puuid}.lanes.{lane}.losses": int(not win),
                        f"players.{puuid}.lanes.{lane}.kda.kills": kills,
                        f"players.{puuid}.lanes.{lane}.kda.deaths": deaths,
                        f"players.{puuid}.lanes.{lane}.kda.assists": assists,
                    },
                    "$addToSet": {
                        "matchIds": match_id,
                        f"players.{puuid}.matchIds": match_id,
                        f"lanes.{lane}.matchIds": match_id,
                        f"players.{puuid}.lanes.{lane}.matchIds": match_id
                    },
                    "$set": {
                        f"players.{puuid}.name": name
                    }
                },
                upsert=True
            ))

    if operations:
        bulk_update_champions(operations)

def atualizar_champions():
    matches = get_all_matches()
    
    for match in matches:
        update_champions(match)

def atualizar_winrate():
    campeoes = get_all_champions()
    for doc in campeoes:
        champion = doc["champion"]

        total_matches = doc.get("totalMatches", 0)
        total_wins = doc.get("wins", 0)
        win_rate = round((total_wins / total_matches) * 100, 2) if total_matches > 0 else 0

        updates = {
            "winRate": win_rate
        }

        players_updates = {}

        for puuid, stats in doc.get("players", {}).items():
            p_total = stats.get("totalMatches", 0)
            p_wins = stats.get("wins", 0)
            p_winrate = round((p_wins / p_total) * 100, 2) if p_total > 0 else 0
            players_updates[f"players.{puuid}.winRate"] = p_winrate

        # junta tudo
        updates.update(players_updates)

        champions_collection.update_one(
            {"champion": champion},
            {"$set": updates}
        )

        print(f"[OK] {champion}: winRate geral e de jogadores atualizados.")
