import tempfile, threading, pathlib
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from flask import Flask
from auth import install
import app
with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
    test=Flask("app",instance_path=td)
    install(test)
    for r in app.app.url_map.iter_rules():
        if r.endpoint not in ("static","login","logout"):
            test.add_url_rule(r.rule,r.endpoint,app.app.view_functions[r.endpoint],methods=list(r.methods))
    app.app=test
    server=make_server("127.0.0.1",0,test)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    b=p.chromium.launch(channel="msedge",headless=True)
    page=b.new_page()
    page.on("pageerror", lambda e: print("JS ERROR",e))
    page.set_default_timeout(6000)
    page.goto("http://127.0.0.1:%d"%server.server_port)
    for field,value in [("username","demo"),("password","temp-only-123"),("confirm","temp-only-123")]:
        page.fill("[name="+field+"]",value)
    page.click("button")
    page.wait_for_selector(".stats")
    page.select_option("#favorite",index=1)
    assert page.inner_text("#favInfo")
    page.click("[data-tab=predict]")
    page.wait_for_selector(".factor")
    assert "CatBoost" in page.inner_text("#models")
    s=app.svc
    h,a=next((h,a) for h in s.current_teams for a in s.current_teams if a!=h and not ((s.df.Season==s.current_season)&(s.df.HomeTeam==h)&(s.df.AwayTeam==a)).any())
    page.select_option("#home",h)
    page.select_option("#away",a)
    page.click("#savePick")
    page.wait_for_selector("#saveMsg:not(:empty)")
    print(page.inner_text("#saveMsg"))
    page.click("[data-tab=history]")
    page.wait_for_selector("#picks .pickrow")
    for tab in ("history","dashboard","predict","model"):
        page.set_viewport_size(dict(width=390,height=844))
        page.click("[data-tab="+tab+"]")
        page.wait_for_timeout(450)
        print(tab,page.evaluate("document.documentElement.scrollWidth"))
    b.close()
    server.shutdown()
    from src.tracking import ledger
    try: ledger(td,s,(h,a))
    except ValueError: pass
    else: raise AssertionError("duplicate")
    import pandas as pd
    g=s.df.iloc[-1:].copy()
    g["HomeTeam"],g["AwayTeam"],g["Date"]=h,a,pd.Timestamp.today().normalize()+pd.Timedelta(days=1)
    s.df=pd.concat([s.df,g])
    rows=ledger(td,s)
    assert len(rows)==1 and rows[0]["actual"]==g.Result.iloc[0]
    print("PASS")

