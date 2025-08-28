from datetime import datetime
from pymongo import MongoClient, UpdateOne
from pymongo.errors import DuplicateKeyError
from typing import List

client = MongoClient("mongodb://localhost:27017/")
db = client["lol_flex_db"]

raw_matches_collection = db["raw_matches"]
flex_players_collection = db["flex_players"]
matches_collection = db["matches"]
champions_collection = db["champions"]

matches_collection.create_index("matchId", unique=True)

# Raw matches
def get_raw_match_ids() -> set[str]:
    result = set()
    for doc in raw_matches_collection.find({}, {"_id": 0, "metadata.matchId": 1}):
        metadata = doc.get("metadata")
        if metadata and "matchId" in metadata:
            result.add(metadata["matchId"])
    return result

def save_raw_match(data: dict) -> None:
    try:
        raw_matches_collection.insert_one(data)
        print(f'Match {data["metadata"]["matchId"]}  salva com sucesso')
    except Exception as e:
        print(f'Nao foi possivel salver: {e}')


def get_raw_match_by_id(match_id : str):
    match = raw_matches_collection.find_one({"metadata.matchId": match_id})

    if(match):
        return match
    else:
        print("Partida nao encontrada")
        return

def get_all_raw_matches() -> list[dict]:
    return list(raw_matches_collection.find())

# Matches
def get_all_matches() -> list[dict]:
    return list(matches_collection.find())

def match_exists(match_id: str) -> bool:
    return matches_collection.find_one({"matchId": match_id}) is not None

def save_match(data: dict, overwrite: bool = False):
    try:
        if overwrite:
            matches_collection.update_one(
                {"matchId": data["matchId"]},
                {"$set": data},
                upsert=True
            )
        else:
            matches_collection.insert_one(data)
    except DuplicateKeyError:
        print(f"[WARN] Match {data['matchId']} já existe.")
    except Exception as e:
        print(f"[ERROR] Falha ao salvar match estruturada: {e}")

def get_structured_matches_by_ids(match_ids: list[str]) -> list[dict]:
    return list(matches_collection.find({"matchId": {"$in": match_ids}}))

def get_match_by_id(match_id: str):
    return matches_collection.find_one({"matchId": match_id}, {"_id": 0})

def get_matches_by_ids(match_ids: list[str]) -> list[dict]:
    return list(matches_collection.find({"matchId": {"$in": match_ids}}, {"_id": 0}))

def get_matches_by_player_in_interval(match_ids, start, end):
    query = {
        "matchId": {"$in": match_ids},
        "date": {
            "$gte": start,
            "$lte": end
        }
    }
    return matches_collection.find(query, {"_id": 0})

# Flex players
def get_all_players():
    return list(flex_players_collection.find({}, {"_id": 0}))

def get_all_players_puuids() -> list[str]:
    return [p["puuid"] for p in flex_players_collection.find({}, {"puuid": 1})]

def get_player_by_puuid(puuid: str) -> dict | None:
    return flex_players_collection.find_one({"puuid": puuid})

def get_match_ids_by_player(puuid: str) -> list[str]:
    player = get_player_by_puuid(puuid)
    return player.get("matchIds", []) if player else []


def update_flex_player_match(puuid: str, name: str, tag: str, match_id: str) -> None:
    """
    Atualiza (ou insere) um jogador da flex com nome, tag e novo match_id.
    """
    try:
        flex_players_collection.update_one(
            {"_id": puuid},
            {
                "$set": {
                    "name": name or "Desconhecido",
                    "tag": tag or ""
                },
                "$addToSet": {"matchIds": match_id}
            },
            upsert=True
        )
        print(f"Jogador {name}#{tag} atualizado com match {match_id}")
    except Exception as e:
        print(f"Erro ao atualizar jogador {puuid}: {e}")

def update_champion_stats_for_player(puuid: str, champions_data: list[dict]) -> None:
    flex_players_collection.update_one(
        {"puuid": puuid},
        {"$set": {"champions": champions_data}}
    )

def update_player_ranking(puuid: str, ranking_data: dict) -> None:
    flex_players_collection.update_one(
        {"puuid": puuid},
        {"$set": {"ranking": ranking_data}}
    )

def truncate_player_ranking(puuid: str):
    flex_players_collection.update_many({"puuid" : puuid}, { "$unset": {
        "ranking": ""
    }})

def update_player_lane_stats(puuid: str, lane_stats: dict) -> None:
    flex_players_collection.update_one(
        {"puuid": puuid},
        {"$set": {"laneStats": lane_stats}}
    )

# Champions
def get_all_champions() -> list[dict]:
    return list(champions_collection.find({}, {"_id": 0}).sort("champion"))

def get_champion_stats(champion: str) -> dict | None:
    return champions_collection.find_one({"champion": champion}, {"_id": 0})

def get_champions_by_player_puuid(puuid: str):
    query = {f"players.{puuid}": {"$exists": True}}
    projection = {
        "_id": 0,
        "champion": 1,
        f"players.{puuid}": 1
    }

    docs = champions_collection.find(query, projection)
    resultado = []

    for doc in docs:
        stats = doc["players"][puuid]
        resultado.append({
            "champion": doc["champion"],
            **stats
        })

    return resultado

def bulk_update_champions(operations: List[UpdateOne]) -> None:
    if not operations:
        return

    try:
        result = champions_collection.bulk_write(operations, ordered=False)
        print(f"[OK] Bulk update de campeões: {result.modified_count} modificados.")
    except Exception as e:
        print(f"[ERROR] Erro no bulk update de campeões: {e}")
