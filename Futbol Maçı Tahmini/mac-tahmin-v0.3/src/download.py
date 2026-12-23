"""football-data.co.uk'tan Süper Lig (T1) CSV dosyalarını indirir.

Türkiye'deki bazı servis sağlayıcılarda football-data.co.uk alan adı DNS
seviyesinde engelli bir IP'ye çözülüyor (kendinden imzalı sertifika hatası).
Bu durumda alan adı Cloudflare DNS-over-HTTPS ile çözülüp doğrudan doğru IP'ye
(SNI ve sertifika doğrulaması korunarak) bağlanılır.

Kullanım:  python -m src.download            (yalnızca güncel sezonu yeniler)
           python -m src.download --all      (tüm sezonları indirir)
"""
import argparse
import sys

import requests
import urllib3

from .config import ALL_SEASONS, CURRENT_SEASON, RAW_DIR

UA = {"User-Agent": "Mozilla/5.0 (MatchPulse-AI student project)"}
HOST = "football-data.co.uk"


def _resolve_doh(host: str) -> str:
    r = requests.get("https://cloudflare-dns.com/dns-query",
                     params={"name": host, "type": "A"},
                     headers={"accept": "application/dns-json"}, timeout=15)
    answers = [a["data"] for a in r.json().get("Answer", []) if a.get("type") == 1]
    if not answers:
        raise RuntimeError(f"{host} çözülemedi")
    return answers[0]


def _get_via_ip(path: str) -> bytes:
    ip = _resolve_doh(HOST)
    pool = urllib3.HTTPSConnectionPool(ip, port=443, server_hostname=HOST,
                                       assert_hostname=HOST, timeout=60,
                                       cert_reqs="CERT_REQUIRED",
                                       ca_certs=requests.certs.where())
    r = pool.request("GET", path, headers={**UA, "Host": HOST})
    if r.status != 200:
        raise RuntimeError(f"HTTP {r.status} - {path}")
    return r.data


def fetch(season: str) -> bytes:
    path = f"/mmz4281/{season}/T1.csv"
    try:
        r = requests.get(f"https://www.{HOST}{path}", headers=UA, timeout=30)
        r.raise_for_status()
        return r.content
    except Exception as exc:  # engelli DNS / SSL hatası -> DoH ile tekrar dene
        print(f"  doğrudan erişim başarısız ({type(exc).__name__}), DoH ile deneniyor...")
        return _get_via_ip(path)


def download(seasons) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for s in seasons:
        data = fetch(s)
        (RAW_DIR / f"T1_{s}.csv").write_bytes(data)
        n_rows = data.count(b"\n") - 1
        print(f"  {s}: {n_rows} maç satırı")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--all", action="store_true")
    args = p.parse_args()
    seasons = ALL_SEASONS if args.all else [CURRENT_SEASON]
    missing = [s for s in ALL_SEASONS if not (RAW_DIR / f"T1_{s}.csv").exists()]
    download(sorted(set(seasons) | set(missing)))
    sys.exit(0)

def refresh_fixtures():
    path = "/fixtures.csv"
    try:
        r = requests.get(f"https://www.{HOST}{path}", headers=UA, timeout=12)
        r.raise_for_status()
        data = r.content
    except requests.RequestException:
        data = _get_via_ip(path)
    if b"HomeTeam,AwayTeam" in data[:200]:
        (RAW_DIR / "fixtures.csv").write_bytes(data)
