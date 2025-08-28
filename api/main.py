from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.db import get_all_champions, get_champions_by_player_puuid, get_matches_by_player_in_interval, get_player_by_puuid, raw_matches_collection, matches_collection, flex_players_collection
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/matches")
def listar_partidas():
    try:
        matches = list(matches_collection.find({}, {"_id": 0,}))
        return matches
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/matches/{matchId}")
def listar_partida(matchId : str):
    try:
        match = matches_collection.find_one({"matchId": matchId}, {"_id": 0})
        return match
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.get("/players")
def listar_players():
    try:
        players = list(flex_players_collection.find({}, {"_id": 0}).sort("ranking.winRate", -1))
        return players
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/players/{puuid}/matches")
def listar_partidas_por_player(puuid: str):
    try:
        player = flex_players_collection.find_one({"puuid": puuid})
        if not player:
            raise HTTPException(status_code=404, detail="Player não encontrado")

        match_ids = player.get("matchIds", [])
        if not match_ids:
            return []

        partidas = list(matches_collection.find(
            {"matchId": {"$in": match_ids}},
            {"_id": 0}  # ← remove o ObjectId da resposta
        ).sort("date", -1))

        return partidas
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/players/{puuid}/champions")
def listar_champions_do_player(puuid: str):
    try:
        campeoes = get_champions_by_player_puuid(puuid)
        return campeoes
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/players/{puuid}/matches/lane/{lane}")
def listar_partidas_por_player_por_lane(puuid: str, lane: str):
    try:
        player = flex_players_collection.find_one({"puuid": puuid})
        if not player:
            raise HTTPException(status_code=404, detail="Player não encontrado")
        
        lane_stats = player.get("laneStats", {})
        lane_data = lane_stats.get(lane.upper())
        if not lane_data:
            return []
        
        match_ids = lane_data.get("matchIds", [])
        if not match_ids:
            return []

        partidas = list(matches_collection.find(
            {"matchId": {"$in": match_ids}},
            {"_id": 0}
        ).sort("date", -1))

        return partidas
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/champions")
def listar_champions():
    champions = get_all_champions()
    return champions

@app.get("/players/{puuid}/evolution")
def evolucao_winrate(puuid: str, start, end):
        player = get_player_by_puuid(puuid)
        if not player:
            raise HTTPException(status_code=404, detail="Player não encontrado")
        
        match_ids = player.get("matchIds", [])
        if not match_ids:
            return []
        
        start_date = datetime.strptime(start, "%Y-%m-%d")
        end_date = datetime.strptime(end, "%Y-%m-%d")

        print(start_date)
        print(end_date)
        partidas = get_matches_by_player_in_interval(match_ids, start_date, end_date)

        stats_by_day = {}

        for match in partidas:
            timestamp = match["date"]
            data: datetime = match["date"]
            data_str = data.strftime("%Y-%m-%d")
            participante = None
            for team in ["teamA", "teamB"]:
                for p in match.get(team, []):
                    if p.get("puuid") == puuid:
                        participante = p
                        break
                if participante:
                    break
            if not participante:
                continue
            
            stats_by_day.setdefault(data_str, {"total": 0, "wins": 0})

            stats_by_day[data_str]["total"] += 1
            if participante["win"]:
                stats_by_day[data_str]["wins"] += 1
        
        resultado = []
        for data in sorted(stats_by_day):
            stats = stats_by_day[data]
            winrate = stats["wins"]
            # winrate = round((stats["wins"] / stats["total"]) * 100, 2) if stats["total"] > 0 else 0
            resultado.append({
                "date": data,
                "winRate": winrate,
                "matches": stats["total"]
            })

        return resultado