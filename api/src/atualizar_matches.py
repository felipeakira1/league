from db import get_all_matches, matches_collection, raw_matches_collection
from pymongo import UpdateOne

def atualizar_itens_em_partidas():
    matches = get_all_matches()

    updates = []
    for match in matches:
        match_id = match["matchId"]
        raw = raw_matches_collection.find_one({"metadata.matchId": match_id})
        
        if not raw:
            print(f"[WARN] Raw match {match_id} não encontrada.")
            continue

        raw_participants = raw["info"]["participants"]
        updated_teamA = []
        updated_teamB = []

        for p in match["teamA"]:
            raw_p = next((rp for rp in raw_participants if rp["puuid"] == p["puuid"]), None)
            if raw_p:
                p["items"] = [raw_p.get(f"item{i}", None) for i in range(7)]
            updated_teamA.append(p)

        for p in match["teamB"]:
            raw_p = next((rp for rp in raw_participants if rp["puuid"] == p["puuid"]), None)
            if raw_p:
                p["items"] = [raw_p.get(f"item{i}", None) for i in range(7)]
            updated_teamB.append(p)

        updates.append(
            UpdateOne(
                {"matchId": match_id},
                {"$set": {"teamA": updated_teamA, "teamB": updated_teamB}}
            )
        )

    if updates:
        result = matches_collection.bulk_write(updates)
        print(f"[OK] Atualizadas {result.modified_count} partidas.")
    else:
        print("[INFO] Nenhuma atualização necessária.")

if __name__ == "__main__":
    atualizar_itens_em_partidas()
