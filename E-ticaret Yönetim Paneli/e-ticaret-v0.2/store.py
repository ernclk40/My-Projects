import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("store.sqlite3")
STATUSES = ["Hazırlanıyor", "Kargoda", "Teslim Edildi", "İptal Edildi"]
CATEGORIES = ["Elektronik", "Ofis", "Aksesuar", "Giyim"]

PRODUCTS = [
        {"ID": "URN-101", "Ürün Adı": "Kablosuz Oyuncu Kulaklığı", "Kategori": "Elektronik", "Fiyat (₺)": 1850, "Stok": 24, "Satış Adedi": 142},
        {"ID": "URN-102", "Ürün Adı": "Mekanik RGB Klavye", "Kategori": "Elektronik", "Fiyat (₺)": 2400, "Stok": 6, "Satış Adedi": 98},
        {"ID": "URN-103", "Ürün Adı": "Ergonomik Çalışma Koltuğu", "Kategori": "Ofis", "Fiyat (₺)": 6500, "Stok": 4, "Satış Adedi": 35},
        {"ID": "URN-104", "Ürün Adı": "Termos Çelik Kupa 500ml", "Kategori": "Aksesuar", "Fiyat (₺)": 450, "Stok": 58, "Satış Adedi": 210},
        {"ID": "URN-105", "Ürün Adı": "Laptop Soğutucu Stand", "Kategori": "Elektronik", "Fiyat (₺)": 780, "Stok": 9, "Satış Adedi": 115},
    ]
ORDERS = [
        {"Sipariş No": "#SIP-5041", "Müşteri": "Ahmet Yılmaz", "Ürün": "Kablosuz Oyuncu Kulaklığı", "Tutar (₺)": 1850, "Durum": "Teslim Edildi", "Tarih": "2026-12-07"},
        {"Sipariş No": "#SIP-5042", "Müşteri": "Zeynep Kaya", "Ürün": "Ergonomik Çalışma Koltuğu", "Tutar (₺)": 6500, "Durum": "Kargoda", "Tarih": "2026-12-08"},
        {"Sipariş No": "#SIP-5043", "Müşteri": "Mehmet Demir", "Ürün": "Mekanik RGB Klavye", "Tutar (₺)": 2400, "Durum": "Hazırlanıyor", "Tarih": "2026-12-09"},
        {"Sipariş No": "#SIP-5044", "Müşteri": "Elif Şahin", "Ürün": "Termos Çelik Kupa 500ml", "Tutar (₺)": 450, "Durum": "Hazırlanıyor", "Tarih": "2026-12-09"},
    ]

def initialize():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0]:
            return
        db.execute("""CREATE TABLE products(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            category TEXT, price INTEGER CHECK(price>0), stock INTEGER CHECK(stock>=0),
            sold INTEGER DEFAULT 0, photo BLOB, revenue INTEGER DEFAULT 0,
            archived INTEGER DEFAULT 0)""")
        db.execute("CREATE TABLE orders(code TEXT PRIMARY KEY, customer TEXT, product TEXT, amount INTEGER, status TEXT, day TEXT)")
        for p in PRODUCTS:
            db.execute("INSERT INTO products(id,name,category,price,stock,sold,revenue) VALUES(?,?,?,?,?,?,?)",
                       (int(p["ID"][4:]),p["Ürün Adı"],p["Kategori"],p["Fiyat (₺)"],p["Stok"],p["Satış Adedi"],p["Fiyat (₺)"]*p["Satış Adedi"]))
        db.executemany("INSERT INTO orders VALUES(?,?,?,?,?,?)", [tuple(o.values()) for o in ORDERS])
        db.execute("PRAGMA user_version=1")


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as db, db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(sql,args)]


def save(name, category, price, stock, photo, pid=None):
    args = (name.strip(), category, price, stock, photo)
    if pid is None:
        query("INSERT INTO products(name,category,price,stock,photo) VALUES(?,?,?,?,?)", args)
    else:
        query("UPDATE products SET name=?,category=?,price=?,stock=?,photo=? WHERE id=? AND archived=0", args+(pid,))


def remove(pid):
    query("UPDATE products SET archived=1, photo=NULL WHERE id=?", (pid,))


def update_status(code, status):
    if status not in STATUSES:
        raise ValueError(status)
    query("UPDATE orders SET status=? WHERE code=?", (status,code))
