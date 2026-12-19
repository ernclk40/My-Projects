from io import BytesIO
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
import store
from dashboard import theme, overview, money

st.set_page_config(page_title="Mağazam · Store", page_icon="🛍️", layout="wide")
store.initialize()
preferences = st.sidebar.empty()
with preferences.container():
    english = st.selectbox("Dil / Language", ["Türkçe","English"], key="language") == "English"

    def t(tr, en):
        return en if english else tr

    dark = st.toggle(t("Koyu tema","Dark mode"), key="dark")
theme(t, dark)

labels = dict(zip(store.CATEGORIES + store.STATUSES,
                  ["Electronics","Office","Accessories","Clothing","Preparing","Shipped","Delivered","Cancelled"]))


def translate(value):
    return labels.get(value,value) if english else value


pages = t(["Genel bakış","Ürün ve stok","Sipariş takibi","AI asistanı"],
          ["Overview","Products & stock","Orders","AI assistant"])
icons = ["grid_view","inventory_2","local_shipping","auto_awesome"]
page = st.sidebar.radio(t("MAĞAZA MENÜSÜ","STORE MENU"),range(4),
                        format_func=lambda i:f":material/{icons[i]}:　{pages[i]}", key="page")
st.sidebar.divider()
st.sidebar.caption(t("Yerel kayıt · SQLite · v0.2","Local storage · SQLite · v0.2"))
products = store.query("SELECT id,name,category,stock,price,sold,photo IS NOT NULL AS has_photo FROM products WHERE archived=0 ORDER BY id DESC")
orders = store.query("SELECT * FROM orders ORDER BY day DESC,code DESC")
totals = store.query("SELECT SUM(revenue) AS revenue,SUM(sold) AS sold FROM products")[0]
if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))


def done(message):
    st.session_state.notice = message
    st.rerun()


def thumbnail(upload):
    with Image.open(upload) as img:
        if img.width*img.height > 20000000:
            raise ValueError()
        img.thumbnail((800,800))
        buf = BytesIO()
        ImageOps.exif_transpose(img).convert("RGBA").save(buf,"WEBP",quality=88)
        return buf.getvalue()


def editor(item=None, photo=None):
    p = item or dict(id=None,name="",category="Elektronik",price=500,stock=20)
    with st.form(f'product-{p["id"]}',clear_on_submit=item is None):
        left,right = st.columns(2)
        name = left.text_input(t("Ürün adı","Product name"),p["name"],max_chars=120)
        category = right.selectbox(t("Kategori","Category"),store.CATEGORIES,
                                   index=store.CATEGORIES.index(p["category"]),format_func=translate)
        price = left.number_input(t("Fiyat (₺)","Price (₺)"),min_value=1,value=p["price"])
        stock = right.number_input(t("Stok","Stock"),min_value=0,value=p["stock"])
        upload = st.file_uploader(t("Ürün görseli","Product image"),type=["jpg","jpeg","png","webp"],max_upload_size=5)
        clear = photo and st.checkbox(t("Görseli kaldır","Remove image"),key=f'clear-{p["id"]}')
        if st.form_submit_button(t("Kaydet","Save") if item else t("Ürün ekle","Add product"),type="primary"):
            if not name.strip():
                st.error(t("Ürün adı girin.","Enter a product name."))
                return
            try:
                image = thumbnail(upload) if upload else (None if clear else photo)
            except (ValueError,OSError,UnidentifiedImageError,Image.DecompressionBombError):
                st.error(t("Geçerli bir görsel seçin (en fazla 20 MP).","Choose a valid image up to 20 MP."))
                return
            store.save(name,category,price,stock,image,p["id"])
            done(t("Ürün kaydedildi.","Product saved."))


if page == 0:
    overview(products,orders,totals,t,translate)
elif page == 1:
    st.title(pages[1])
    with st.expander(t("＋ Yeni ürün","＋ New product")):
        editor()
    st.subheader(t("Ürün kataloğu","Product catalog")+f" · {len(products)}")
    if not products:
        st.info(t("Henüz ürün yok.","No products yet."))
    for p in products:
        pid = p["id"]
        photo = store.query("SELECT photo FROM products WHERE id=?", (pid,))[0]["photo"] if p["has_photo"] else None
        with st.container(border=True):
            pic,detail,cost,stock = st.columns([1,4,2,2],vertical_alignment="center")
            if photo:
                pic.image(photo,width=76)
            else:
                pic.subheader({101:"🎧",102:"⌨️",103:"🪑",104:"☕",105:"💻"}.get(pid,"📦"))
            detail.text(p["name"])
            detail.caption(f'URN-{pid} · {translate(p["category"])} · {p["sold"]} '+t("satış","sold"))
            cost.write(money(p["price"]))
            stock.badge(t("Stok","Stock")+f' · {p["stock"]}',color="orange" if p["stock"]<10 else "green")
            with st.expander(t("Düzenle veya sil","Edit or delete")):
                editor(p,photo)
                confirm = st.checkbox(t("Bu ürünü katalogdan silmeyi onaylıyorum.","Confirm removal from catalog."),key=f"confirm-{pid}")
                if st.button(t("Ürünü sil","Delete product"),key=f"delete-{pid}",disabled=not confirm):
                    store.remove(pid)
                    done(t("Ürün katalogdan silindi.","Product removed from catalog."))
elif page == 2:
    st.title(pages[2])
    selected = st.selectbox(t("Durum filtresi","Filter by status"),[""]+store.STATUSES,
                            format_func=lambda s:translate(s) if s else t("Tümü","All"))
    for o in orders:
        if selected and selected != o["status"]:
            continue
        with st.container(border=True):
            a,b,c = st.columns([3,2,1],vertical_alignment="bottom")
            a.write(o["code"]+" · "+o["customer"])
            a.caption(o["product"]+" · "+money(o["amount"])+" · "+o["day"])
            status = b.selectbox(t("Durum","Status"),store.STATUSES,index=store.STATUSES.index(o["status"]),
                                 format_func=translate,key="status"+o["code"])
            if c.button(t("Güncelle","Update"),key=o["code"]):
                store.update_status(o["code"],status)
                done(t("Sipariş güncellendi.","Order updated."))
else:
    st.title(pages[3])
    st.caption(t("Mağaza verilerine dayalı kural tabanlı öneriler.","Rule-based suggestions using store data."))
    if not products:
        st.info(t("Analiz için ürün ekleyin.","Add products to start analysis."))
        st.stop()
    low = [p["name"] for p in products if p["stock"]<10]
    if low:
        st.warning(t("Stok 10 adedin altında · ","Fewer than 10 in stock · ")+", ".join(low))
    best = max(products,key=lambda p:p["sold"])
    if best["sold"]:
        st.success(t("En çok satan · ","Best seller · ")+best["name"]+f' ({best["sold"]})')
    question = st.text_input(t("Stok, kampanya veya ciro hakkında sorun","Ask about stock, promotions or revenue")).lower()
    if st.button(t("Analiz et","Analyze"),type="primary") and question:
        if any(w in question for w in ["stok","tedarik","stock","inventory"]):
            st.write(t("Tedarik gereken ürün sayısı","Products to restock")+f" · {len(low)}")
        elif any(w in question for w in ["indirim","kampanya","discount","promotion","campaign"]):
            slow = min(products,key=lambda p:p["sold"])
            st.write(t("%15 sepet indirimi önerisi · ","Suggested 15% cart discount · ")+slow["name"])
        else:
            st.write(t("Toplam ciro","Revenue")+" · "+money(totals["revenue"]))
