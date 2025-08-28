from atualizar_matches import atualizar_itens_em_partidas
from atualizar_lane_stats import atualizar_lane_stats
from update_matches import update_matches
from save_match_ids_by_player import save_match_ids_by_player
from process_raw_matches import processar_all_raw_matches
from update_player_rankings import atualizar_ranking_jogadores
from atualizar_champions2 import atualizar_champions, atualizar_winrate
from db import champions_collection

import os
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")



def main():
    # update_matches(count=15, bloqued_puuids=['WnXBc73DSlzTOpaJi4hEcYa4gQ_bM4D_HovRVnt-cOhKvIgj_ly0e2JbF6JTDW22zAx8LI48kDw8Tg', 'xumDC5_C6ZXoU4ZMqO0Enq9giEMlE8VqR-7HhFTmJU657LU_upXthp4TonC8YJO0NbJY72UiUSll1Q', 'p1b7EddeAhC-sJ7YpQX_TcIR36Wl94ctM8uv9BmPw2Xmk9FNkpYlaX-NWeCVGNDwpFC8AiA-jSnNWA', '9sK_vi9NH8laYBrHxpwDtbvJ48l2NmmT6dDY6--j-96Xr5_0yOjmZDdbmFfOnfk-O1iqFjS44X_tZA'])
    # save_match_ids_by_player()
    # processar_all_raw_matches(force=True)
    # atualizar_champions()
    # atualizar_winrate()
    # atualizar_ranking_jogadores()
    atualizar_lane_stats()
    # atualizar_itens_em_partidas()
    # champions_collection.delete_many({})

if __name__ == "__main__":
    main()
