"""MatchPulse AI - ortak ayarlar."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "models"

# football-data.co.uk sezon kodları. 1617 yalnızca Elo "ısınma" sezonu olarak
# kullanılır; model son 10 sezonla (2017-18 ... 2026-27) eğitilir/değerlendirilir.
WARMUP_SEASON = "1617"
SEASONS = ["1718", "1819", "1920", "2021", "2122", "2223", "2324", "2425", "2526", "2627"]
ALL_SEASONS = [WARMUP_SEASON] + SEASONS
CURRENT_SEASON = SEASONS[-1]

# Zaman sıralı doğrulama düzeni
TRAIN_SEASONS = ["1718", "1819", "1920", "2021", "2122", "2223", "2324"]
VALID_SEASONS = ["2425"]
TEST_SEASONS = ["2526", "2627"]

BASE_URL = "https://www.football-data.co.uk/mmz4281/{season}/T1.csv"

# Aynı kulübün sezonlar arasında farklı yazılan adları
TEAM_ALIASES = {"Erzurum BB": "Erzurumspor"}

# Arayüzde gösterilecek Türkçe adlar
DISPLAY_NAMES = {
    "Ad. Demirspor": "Adana Demirspor", "Adanaspor": "Adanaspor",
    "Akhisar Belediyespor": "Akhisarspor", "Alanyaspor": "Alanyaspor",
    "Altay": "Altay", "Amedspor": "Amedspor", "Ankaragucu": "Ankaragücü",
    "Antalyaspor": "Antalyaspor", "Besiktas": "Beşiktaş", "Bodrumspor": "Bodrum FK",
    "Bursaspor": "Bursaspor", "Buyuksehyr": "Başakşehir", "Corum": "Çorum FK",
    "Denizlispor": "Denizlispor", "Erzurumspor": "Erzurumspor", "Eyupspor": "Eyüpspor",
    "Fenerbahce": "Fenerbahçe", "Galatasaray": "Galatasaray", "Gaziantep": "Gaziantep FK",
    "Gaziantepspor": "Gaziantepspor", "Genclerbirligi": "Gençlerbirliği",
    "Giresunspor": "Giresunspor", "Goztep": "Göztepe", "Hatayspor": "Hatayspor",
    "Istanbulspor": "İstanbulspor", "Karabukspor": "Karabükspor",
    "Karagumruk": "Fatih Karagümrük", "Kasimpasa": "Kasımpaşa", "Kayserispor": "Kayserispor",
    "Kocaelispor": "Kocaelispor", "Konyaspor": "Konyaspor", "Osmanlispor": "Osmanlıspor",
    "Pendikspor": "Pendikspor", "Rizespor": "Çaykur Rizespor", "Samsunspor": "Samsunspor",
    "Sivasspor": "Sivasspor", "Trabzonspor": "Trabzonspor", "Umraniyespor": "Ümraniyespor",
    "Yeni Malatyaspor": "Yeni Malatyaspor",
}

MAX_GOALS = 7  # skor matrisi 0..7


def season_label(code: str) -> str:
    return f"20{code[:2]}-{code[2:]}"
