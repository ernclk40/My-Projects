from html import escape
import streamlit as st


def theme(t, dark):
    st.html("""
    <style>
    [data-testid=stHeader]{background:transparent}
    .stMainBlockContainer{padding-top:3.6rem;max-width:1540px}
    [data-testid=stSidebar]{border-right:1px solid #dfe7ee}
    [data-testid=stSidebar] label[data-baseweb=radio]{padding:12px;margin:0;border-radius:10px}
    [data-testid=stSidebar] label[data-baseweb=radio]>div:first-child{display:none}
    [data-testid=stSidebar] label[data-baseweb=radio]:hover{background:#f4f7fa}
    [data-testid=stSidebar] label:has(input:checked){background:#def5ef;color:#086c62}
    [data-testid=stSidebar] label:has(input:checked) p{font-weight:650}
    .brand{display:flex;align-items:center;gap:12px;font:bold 23px system-ui;margin-bottom:30px}
    .brand svg{background:#087f74;padding:9px;border-radius:13px}
    .board{display:grid;gap:20px;font:14px/1.5 system-ui;color:#172942}
    .board section,[data-testid=stForm]{background:white;border:1px solid #dfe7ee;border-radius:17px;padding:22px;box-shadow:0 3px 7px #243e5805;min-width:0}
    .board .hero{background:#12334a;color:white;border-color:#12334a}
    .hero .muted{color:#bfe5e3}
    .row,.stats,.charts{display:flex;align-items:center;justify-content:space-between;gap:12px}
    .stats,.charts{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
    .charts{grid-template-columns:1.25fr 1fr;align-items:stretch}
    .muted{color:#566b80;font-size:13px;font-weight:500}
    .board strong{font-size:17px;letter-spacing:-.4px}
    .amount{font-weight:700;font-size:clamp(22px,2vw,34px);letter-spacing:-1px;margin:9px 0}
    .chip{border-radius:8px;font-size:12px;font-weight:600;padding:4px 9px;white-space:nowrap}
    .track{height:7px;border-radius:9px;background:#eef2f7;margin-top:6px}
    .track div{height:100%;background:#5976d8;border-radius:9px}
    .orders{overflow:auto}
    .orders table{width:100%;white-space:nowrap;font-size:14px;margin-top:14px}
    .orders table :is(th,td){border:0;border-bottom:1px solid #edf1f5;text-align:left;padding:12px 9px}
    .orders th{background:#f6f8fb;color:#566b80;font-size:12px}
    @media(max-width:1150px){.stats{grid-template-columns:repeat(2,1fr)}.charts{grid-template-columns:1fr}}
    @media(max-width:540px){.stats section{padding:12px}.stats{gap:8px}.board section{padding:15px}.amount{font-size:20px}}
    </style>""")
    st.sidebar.html("""<div class="brand"><svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linejoin="round"><path d="M4 7h16l1 14H3zM8 10V6a4 4 0 0 1 8 0v4M8 16l3-3 2 2 4-4"/></svg>"""+t("Mağazam","My store")+"</div>")


    if dark:
        st.html("""<style>
        .stApp,[data-testid=stSidebar],.board,[data-testid=stHeader]{
          --st-background-color:#101929;--st-secondary-background-color:#1a293e;
          --st-text-color:#e7eff9;--st-border-color:#334760;
          background:#101929!important;color:#e7eff9!important}
        [data-testid=stSidebar],.board section:not(.hero),[data-testid=stForm],
        [data-testid=stFileUploaderDropzone],.orders th,.stApp button[kind=secondary],
        [data-baseweb=select]>div,[data-baseweb=base-input],.stApp input{
          background:#1a293e!important;color:#e7eff9!important;border-color:#334760!important}
        .stApp :is(h1,h2,h3,label,[data-testid=stCaptionContainer],summary),.muted,.orders th{color:#c2d3e8!important}
        .board svg{fill:#b6cbe0}.track{background:#334760}
        .orders table :is(th,td){border-color:#334760}
        [data-testid=stSidebar] label:has(input:checked),[data-testid=stSidebar] label[data-baseweb=radio]:hover{background:#114b4e!important;color:#86efe0!important}
        </style>""")


def money(n):
    return f"₺{n:,.0f}".replace(",", ".")


def trend(t):
    values = [42000,38500,51000,49200,68000,84500,79000]
    pts = [(55+i*84, 246-v/400) for i,v in enumerate(values)]
    line = " ".join(f"{x},{y}" for x,y in pts)
    svg = """<svg viewBox="0 0 590 288" width="100%" style="margin-top:20px" fill="#607388" font-size="14">
    <defs><linearGradient id="sea" x2="0" y2="1"><stop stop-color="#14b89e" stop-opacity=".32"/><stop offset="1" stop-color="#14b89e" stop-opacity=".02"/></linearGradient></defs>"""
    for k in range(0,101,25):
        y = 246-k*2.5
        if y >= 0:
            svg += f'<path d="M55 {y}H559" stroke="#dde6ee" stroke-dasharray="4 4"/><text x="0" y="{y+5}">{k} {t("B","K")}</text>'
    svg += f'<polygon points="55,246 {line} 559,246" fill="url(#sea)"/><polyline points="{line}" fill="none" stroke="#099785" stroke-width="4" stroke-linejoin="round"/>'
    for (x,y),day,v in zip(pts,t("Pzt Sal Çar Per Cum Cmt Paz","Mon Tue Wed Thu Fri Sat Sun").split(),values):
        svg += f'<circle cx="{x}" cy="{y}" r="5" fill="white" stroke="#099785" stroke-width="3"><title>{money(v)}</title></circle><text x="{x}" y="275" text-anchor="middle">{day}</text>'
    return svg+"</svg>"



def overview(products, orders, totals, t, translate):
    active = sum(o["status"] not in ["Teslim Edildi","İptal Edildi"] for o in orders)
    green, blue, orange, gray = ("#09695e","#ddf6ee"), ("#3854ac","#e9efff"), ("#a14708","#fff0da"), ("#50647a","#edf2f7")
    def chip(label, colors):
        return f'<span class="chip" style="color:{colors[0]};background:{colors[1]}">{label}</span>'
    cards = [
        (t("Toplam ciro","Revenue"), money(totals["revenue"]), t("Tüm zamanlar","All time"), green),
        (t("Satılan ürün","Units sold"), totals["sold"], t("Tüm zamanlar","All time"), green),
        (t("Aktif sipariş","Active orders"), active, t("Devam eden","In progress"), blue),
        (t("Kritik stok","Low stock"), sum(p["stock"]<10 for p in products), t("10 adedin altı","Under 10 units"), orange)]
    html = '<div class="board"><div class="row"><b style="font-size:30px;letter-spacing:-1px">'+t("Genel bakış","Overview")+'</b>'+chip(t("●　Yerel mağaza","●　Local store"),gray)+'</div><div class="stats">'
    for i,(label,value,note,color) in enumerate(cards):
        html += f'<section class="{"hero" if not i else ""}"><div class="muted">{label}</div><div class="amount">{value}</div>{chip(note,color)}</section>'
    html += '</div><div class="charts"><section><div class="row"><strong>'+t("Haftalık ciro","Weekly revenue")+'</strong>'+chip(t("Örnek · Bin TL","Sample · TRY K"),green)+'</div>'+trend(t)+'</section><section><div class="row"><strong>'+t("Ürün satışları","Product sales")+'</strong><span class="muted">'+t("Adet","Units")+'</span></div>'
    best = sorted(products,key=lambda p:p["sold"],reverse=True)[:5]
    if not best:
        html += t("Ürün yok","No products")
    for p in best:
        n = p["sold"]
        html += f'<div class="row" style="margin-top:16px"><span>{escape(p["name"])}</span><b>{n}</b></div><div class="track"><div style="width:{100*n/max(1,best[0]["sold"])}%"></div></div>'
    html += '</section></div><section class="orders"><strong>'+t("Son siparişler","Recent orders")+'</strong><table><thead><tr>'
    headers = t(["Sipariş No","Müşteri","Ürün","Tutar","Durum","Tarih"],["Order","Customer","Product","Amount","Status","Date"])
    html += ''.join(f'<th>{c}</th>' for c in headers)+'</tr></thead><tbody>'
    for o in orders[:5]:
        status = o["status"]
        color = {"Kargoda":blue,"Hazırlanıyor":orange,"Teslim Edildi":green}.get(status,gray)
        html += f'<tr><td><b>{escape(o["code"])}</b></td><td>{escape(o["customer"])}</td><td>{escape(o["product"])}</td><td>{money(o["amount"])}</td><td>{chip(translate(status),color)}</td><td>{o["day"]}</td></tr>'
    st.html(html+'</tbody></table></section></div>')

