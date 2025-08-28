from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb://localhost:27017/")
db = client["lol_flex_db"]
matches = db["matches"]

docs = matches.find({"date": {"$type": "string"}})

for doc in docs:
    try:
        new_date = datetime.fromisoformat(doc["date"])
        matches.update_one({"_id": doc["_id"]}, {"$set": {"date": new_date}})
        print(f"Atualizado: {doc['matchId']}")
    except Exception as e:
        print(f"Erro ao converter {doc.get('matchId')}: {e}")
