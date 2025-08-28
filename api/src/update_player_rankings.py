from db import get_all_players, get_matches_by_ids, truncate_player_ranking, update_player_ranking
from collections import defaultdict

def calcular_estatisticas_partidas(puuid: str, matches):
    total_partidas = 0
    vitorias = 0
    derrotas = 0
    kills = deaths = assists = 0

    for match in matches:
        participantes = match.get("teamA", []) + match.get("teamB", [])
        jogador = next((p for p in participantes if p["puuid"] == puuid), None)
        if not jogador:
            continue

        total_partidas += 1
        kills += jogador["kda"][0]
        deaths += jogador["kda"][1]
        assists += jogador["kda"][2]
        if jogador["win"]:
            vitorias += 1
        else:
            derrotas += 1

    win_rate = round((vitorias / total_partidas) * 100, 2) if total_partidas else 0
    avg_kda = round((kills + assists) / max(deaths, 1), 2) if total_partidas else 0

    return {
        "totalMatches": total_partidas,
        "wins": vitorias,
        "losses": derrotas,
        "winRate": win_rate,
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "avgKDA": avg_kda
    }

def atualizar_ranking_jogadores():
    players = get_all_players()

    for player in players:
        puuid = player["puuid"]
        match_ids = player.get("matchIds", [])
        if not match_ids:
            continue

        matches = get_matches_by_ids(match_ids)
        truncate_player_ranking(puuid)
        stats = calcular_estatisticas_partidas(puuid, matches)

        update_player_ranking(puuid, stats)
        print(f"[OK] Ranking atualizado para {player.get('name', 'Desconhecido')}")
