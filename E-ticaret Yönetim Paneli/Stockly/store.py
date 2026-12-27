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
        db.execute("""CREATE TABLE IF NOT EXISTS order_items(
            code TEXT PRIMARY KEY, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0))""")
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



class StockError(ValueError):
    pass


def adjust(db, pid, qty, amount):
    changed = db.execute("""UPDATE products
        SET stock=stock-?, sold=sold+?, revenue=revenue+?
        WHERE id=? AND stock>=? AND (archived=0 OR ?<0)""",
        (qty,qty,amount,pid,qty,qty))
    if not changed.rowcount:
        raise StockError()


def create_order(customer, pid, qty):
    from datetime import date
    customer = customer.strip()
    if not 1 <= len(customer) <= 100 or type(qty) is not int or not 1 <= qty <= 100000:
        raise ValueError()
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        product = db.execute("SELECT name,price FROM products WHERE id=? AND archived=0",(pid,)).fetchone()
        if not product:
            raise StockError()
        name, price = product
        amount = price*qty
        adjust(db,pid,qty,amount)
        num = db.execute("SELECT COALESCE(MAX(CAST(substr(code,6) AS INTEGER)),5000)+1 FROM orders").fetchone()[0]
        code = f"#SIP-{num}"
        db.execute("INSERT INTO orders VALUES(?,?,?,?,?,?)",
                   (code,customer,name,amount,STATUSES[0],date.today().isoformat()))
        db.execute("INSERT INTO order_items VALUES(?,?,?)",(code,pid,qty))
        return code


def update_status(code, status):
    if status not in STATUSES:
        raise ValueError()
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        old, amount, pid, qty = db.execute("""SELECT status,amount,product_id,quantity
            FROM orders LEFT JOIN order_items USING(code) WHERE code=?""",(code,)).fetchone()
        delta = int(old==STATUSES[-1])-int(status==STATUSES[-1])
        if pid and delta:
            adjust(db,pid,delta*qty,delta*amount)
        db.execute("UPDATE orders SET status=? WHERE code=?", (status,code))
