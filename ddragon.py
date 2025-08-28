import os
import requests
import json
import time
from datetime import datetime
from collections import defaultdict
from mongo_utils import partida_existe, salvar_jogador, salvar_partida, carregar_partidas_salvas

# URL base
base_url = "https://ddragon.leagueoflegends.com/cdn/15.9.1/img/profileicon/"

# Diretório de saída
output_dir = "profile_icons"
os.makedirs(output_dir, exist_ok=True)

# Intervalo de IDs de ícone (ajuste se necessário)
# for icon_id in range(0, 1000):
#     icon_id += 5000
#     image_url = f"{base_url}{icon_id}.png"
#     response = requests.get(image_url)
    
#     if response.status_code == 200:
#         with open(os.path.join(output_dir, f"{icon_id}.png"), "wb") as f:
#             f.write(response.content)
#         print(f"Baixado: {icon_id}.png")
#     else:
#         print(f"Não encontrado: {icon_id}.png (status {response.status_code})")
API_URL = "https://americas.api.riotgames.com"
API_KEY = "RGAPI-bdfc1090-faff-4d87-92ff-279535bf13aa"
FLEX = [('chen chon chen', 'bg4nOnY6csaO_DR23lttw2VTCYihH_xl67etXkHtrcmnFVURIgDDxVZcj9gi'), 
        ('curis goat#BRBR', 'kvaFsu2bzUm43heo4p_fPckuUpPhAlKzIfQakfCPenZNhjssM1YN1l5Y2GLny1OWBH6pT0TubafRTg'),
        ('akira#014', 'UmOl2l6XLo6FXoynGMO3tf6ghDvYuLIRuWOjgyBLiIJQlLTB6zA07wqRzMxhoCOT6i0FUrMiMytuTA'),
        ('deco beleza', 'WnXBc73DSlzTOpaJi4hEcYa4gQ_bM4D_HovRVnt-cOhKvIgj_ly0e2JbF6JTDW22zAx8LI48kDw8Tg'),
        ('O carniça#goat', 'Q7J8gHYBQUG4Jzo55bPVFrx23tApHBmvDPuQkN9vECBeG4ZxwfCvZrVfwOGzSm7-XBTwhEZEL2OpOw'),
        ('peter eipe#peter', '40XQm0N9pXATql74QRv1IXMHsxLWZKhirrbIOprkqqgOvTTJYyyACQF_Ua2DMi2jDlpTd4PDBF5Dow'),
        ('the dan#zitag', '7J-MN-DkYj_pvS-E_K_6FNK8qHKU-YWJKGEmdRmVGhJ55KNTozQOOgmB3HBWcP8pN0njpuS-B2UcdA')
        ]

# Recebea lista de match_ids e flex_ids
def partidas_com_3_ou_mais_flex(match_ids, flex_puuids):
    match_ids_validos = []
    total_requests = 0

    for i, match_id in enumerate(match_ids):
        if total_requests > 0 and total_requests % 100 == 0:
            print("Atingido 100 requisições, aguardando 120 segundos...")
            time.sleep(120)

        if total_requests > 0 and total_requests % 20 == 0:
            print("Aguardando 1 segundo para respeitar limite de 20 req/s...")
            time.sleep(1)

        try:
            match = get_match_data(match_id)
            total_requests += 1

            participantes = match.get("metadata", {}).get("participants", [])
            flex_count = sum(1 for puuid in participantes if puuid in flex_puuids)
            if flex_count >= 3:
                match_ids_validos.append(match_id)
                print(f"Match {match_id} tem {flex_count} jogadores FLEX")
        except Exception as e:
            print(f"Erro ao processar match {match_id}: {e}")

    return match_ids_validos

matches = {}
players = defaultdict(lambda: {"name": "", "matchIds": []})

def get_match_list(puuid, start = 0, count = 1):
    params = {
        "start": start,
        "count": count,
        "api_key": API_KEY
    }
    url = f"{API_URL}/lol/match/v5/matches/by-puuid/{puuid}/ids"
    return requests.get(url, params = params).json()

def get_match_data(match_id):
    params = {
        "api_key": API_KEY
    }
    url = f"{API_URL}/lol/match/v5/matches/{match_id}"
    return requests.get(url, params = params).json()

def getPlayerName(puuid):
    url = f"{API_URL}/riot/account/v1/accounts/by-puuid/{puuid}?api_key={API_KEY}"
    response = requests.get(url)
    accountData = json.loads(response.content)
    return f"{accountData['gameName']}#{accountData['tagLine']}"

def is_flex_game(puuids_in_match):
    return sum(1 for p in puuids_in_match if p in FLEX_PUUIDS) >= 3

def extract_participant_data(p):
    return {
        "puuid": p["puuid"],
        "name": p.get("riotIdGameName", "Unknown"),
        "champion": p["championName"],
        "lane": p["lane"],
        "teamPosition": p["teamPosition"],
        "level": p["champLevel"],
        "kda": (p["kills"], p["deaths"], p["assists"]),
        "damage": p["totalDamageDealtToChampions"],
        "taken": p["totalDamageTaken"],
        "gold": p["goldEarned"],
        "cs": p["totalMinionsKilled"] + p["neutralMinionsKilled"],
        "wardsPlaced": p["wardsPlaced"],
        "wardsKilled": p["wardsKilled"],
        "vision": p["visionScore"],
        "time": p["timePlayed"],
        "nexusKills": p["nexusKills"],
        "win": p["win"]
    }

# Receives a puuid an
def process_matches(seed_puuid):
    match_ids = get_match_list(seed_puuid)

    for match_id in match_ids:
        if(partida_existe(match_id)):
            print("Partida já está salva no banco de dados")
            continue
        match = get_match_data(match_id)
        metadata = match.get("metadata", {})
        info = match.get("info", {})

        if not is_flex_game(metadata.get("participants", [])):
            continue

        timestamp = info.get("gameCreation", 0)
        game_time = datetime.fromtimestamp(timestamp / 1000)
        match_doc = {
            "matchId": match_id,
            "date": game_time,
            "duration": info.get("gameDuration", 0),
            "participants": []
        }

        for p in info.get("participants", []):
            if p.get("riotIdGameName") not in FLEX_PLAYERS:
                continue
            
            pdata = extract_participant_data(p)
            match_doc["participants"].append(pdata)

            players[pdata["puuid"]]["name"] = pdata["name"]
            players[pdata["puuid"]]["matchIds"].append(match_id)

            print(f"{pdata['name']} - {pdata['champion']} - {pdata['teamPosition']} - KDA: {pdata['kda']}")
        
        salvar_partida(match_doc)
        matches[match_id] = match_doc
        print(f"Match salva: {match_id} com {len(match_doc['participants'])} players")

def calcular_kda(kills, deaths, assists):
    return (kills + assists) / deaths if deaths > 0 else kills + assists

def melhor_kda_geral(matches):
    kda_scores = {}

    for match in matches.values():
        for p in match['participants']:
            puuid = p['puuid']
            kills, deaths, assists = p['kda']
            kda = calcular_kda(kills, deaths, assists)
            if puuid not in kda_scores:
                kda_scores[puuid] = []
            kda_scores[puuid].append(kda)

    melhores = sorted(
        [(puuid, sum(kdas)/len(kdas)) for puuid, kdas in kda_scores.items()],
        key=lambda x: x[1],
        reverse=True
    )

    for puuid, media_kda in melhores:
        print(f"{players[puuid]['name']}: KDA médio = {media_kda:.2f}")

def melhor_kda_por_lane(matches, lane="TOP"):
    kda_por_jogador = {}

    for match in matches.values():
        for p in match['participants']:
            if p['teamPosition'] != lane:
                continue
            puuid = p['puuid']
            kills, deaths, assists = p['kda']
            kda = calcular_kda(kills, deaths, assists)
            if puuid not in kda_por_jogador:
                kda_por_jogador[puuid] = []
            kda_por_jogador[puuid].append(kda)

    melhores = sorted(
        [(puuid, sum(kdas)/len(kdas)) for puuid, kdas in kda_por_jogador.items()],
        key=lambda x: x[1],
        reverse=True
    )

    print(f"🏆 Melhor KDA na rota {lane}:")
    for puuid, media_kda in melhores:
        print(f"{players[puuid]['name']}: KDA médio = {media_kda:.2f}")


if __name__ == "__main__":
    FLEX_PUUIDS = [puuid for _, puuid in FLEX]

    match_list = set()
    for name, puuid in FLEX:
        matches = get_match_list(puuid, count=30)
        match_list.update(matches)

    matches_validas = partidas_com_3_ou_mais_flex(match_list, FLEX_PUUIDS)

    print("\nPartidas com 3+ jogadores FLEX:")
    for match_id in matches_validas:
        print(match_id)