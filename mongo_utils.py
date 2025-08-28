from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["lol_flex_db"]

matches_collection = db["matches"]
players_collection = db["players"]

def salvar_partida(match_doc):
    if not matches_collection.find_one({"matchId": match_doc["matchId"]}):
        matches_collection.insert_one(match_doc)
        print(f"Match {match_doc['matchId']} salva")
    else:
        print(f"Match {match_doc['matchId']} já existe")

def salvar_jogador(puuid, player_doc):
    players_collection.update_one(
        {"_id": puuid},
        {
            "$set": {"name": player_doc["name"]},
            "$addToSet": {"matchIds": {"$each": player_doc["matchIds"]}}
        },
        upsert=True
    )

def partida_existe(match_id):
    return matches_collection.find_one({"matchId": match_id}) is not None

def carregar_partidas_salvas():
    partidas = list(matches_collection.find({}))
    print(f"[INFO] {len(partidas)} partidas carregadas do banco de dados")
    return {partida["matchId"]: partida for partida in partidas}