from config import FLEX_PLAYERS, FLEX_PUUIDS
from riot_api import get_match_ids_by_puuid, get_match_data
from db import get_raw_match_ids, save_raw_match
import time

def load_invalid_match_ids(path: str = "match_ids_invalidos_extraidos.txt") -> set[str]:
    with open(path, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}
    
def append_to_invalid(match_id: str, path: str = "match_ids_invalidos_extraidos.txt") -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(match_id + "\n")
    
def update_matches(start: int = 0, count: int = 1, bloqued_puuids: list[str] = []):
    # Obter lista de todos os match_ids
    all_match_ids = set()
    for puuid in FLEX_PUUIDS:
        
        if puuid in bloqued_puuids:
            continue

        print(f"Coletando match IDs do jogador {puuid}")
        match_ids = get_match_ids_by_puuid(puuid, start=start, count=count)
        all_match_ids.update(match_ids)

    print(f"Total de partidas encontradas: {len(all_match_ids)}")

    # Excluir já salvos no banco de dados
    saved_ids = get_raw_match_ids()
    match_ids_invalidos = load_invalid_match_ids()

    print(saved_ids)
    new_ids = all_match_ids - saved_ids - match_ids_invalidos
    print(f"Partidas novas para processar: {len(new_ids)}")

    match_ids_validos = []
    total_requests = 0

    for i, match_id in enumerate(new_ids):
        print(f"Carregando requisicao {i}")
        if total_requests > 0 and total_requests % 100 == 0:
            print("Atingido 100 requisições, aguardando 120 segundos...")
            time.sleep(120)

        if total_requests > 0 and total_requests % 20 == 0:
            print("Aguardando 1 segundo para respeitar limite de 20 req/s...")
            time.sleep(1)

        try:
            match = get_match_data(match_id)
            queue_id = match.get("info", {}).get("queueId")

            if queue_id != 440:
                print(f"Ignorando match {match_id}, não é Ranked Flex (queueId = {queue_id})")
                append_to_invalid(match_id)
                continue

            participantes = match.get("metadata", {}).get("participants", [])
            flex_count = sum(1 for puuid in participantes if puuid in FLEX_PUUIDS)

            if flex_count >= 2:
                match_ids_validos.append(match_id)
                save_raw_match(match)
                print(f"Match {match_id} tem {flex_count} jogadores FLEX")
            else:
                append_to_invalid(match_id)
                print(f"Match {match_id} é flex mas não tem 2")
        except Exception as e:
            print(f"Erro ao processar match {match_id}: {e}")
            
    
    print(f"Numero de partidas salvas no banco de dados: {len(match_ids_validos)}")

print(len(load_invalid_match_ids()))