import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("RIOT_API_KEY")

API_URL = "https://americas.api.riotgames.com"

FLEX_PLAYERS = [('chen chon chen', 'bg4nOnY6csaO_DR23lttw2VTCYihH_xl67etXkHtrcmnFVURIgDDxVZcj9gi-ItC9Kh96-WLKVrnDw'), 
        ('curis goat#BRBR', 'kvaFsu2bzUm43heo4p_fPckuUpPhAlKzIfQakfCPenZNhjssM1YN1l5Y2GLny1OWBH6pT0TubafRTg'),
        ('plein#014', 'UmOl2l6XLo6FXoynGMO3tf6ghDvYuLIRuWOjgyBLiIJQlLTB6zA07wqRzMxhoCOT6i0FUrMiMytuTA'),
        ('deco beleza', 'WnXBc73DSlzTOpaJi4hEcYa4gQ_bM4D_HovRVnt-cOhKvIgj_ly0e2JbF6JTDW22zAx8LI48kDw8Tg'),
        ('O carniça#goat', 'Q7J8gHYBQUG4Jzo55bPVFrx23tApHBmvDPuQkN9vECBeG4ZxwfCvZrVfwOGzSm7-XBTwhEZEL2OpOw'),
        ('peter eipe#peter', '40XQm0N9pXATql74QRv1IXMHsxLWZKhirrbIOprkqqgOvTTJYyyACQF_Ua2DMi2jDlpTd4PDBF5Dow'),
        ('the dan#zitag', '7J-MN-DkYj_pvS-E_K_6FNK8qHKU-YWJKGEmdRmVGhJ55KNTozQOOgmB3HBWcP8pN0njpuS-B2UcdA')
        # ('EstrellaY#0001', 'xumDC5_C6ZXoU4ZMqO0Enq9giEMlE8VqR-7HhFTmJU657LU_upXthp4TonC8YJO0NbJY72UiUSll1Q'),
        # ('Tlgd né vida#br1', 'p1b7EddeAhC-sJ7YpQX_TcIR36Wl94ctM8uv9BmPw2Xmk9FNkpYlaX-NWeCVGNDwpFC8AiA-jSnNWA'),
        # ('multi goat#br2', '9sK_vi9NH8laYBrHxpwDtbvJ48l2NmmT6dDY6--j-96Xr5_0yOjmZDdbmFfOnfk-O1iqFjS44X_tZA')
        ]

FLEX_PUUIDS = [puuid for _, puuid in FLEX_PLAYERS]

REQUESTS_PER_MIN = 95