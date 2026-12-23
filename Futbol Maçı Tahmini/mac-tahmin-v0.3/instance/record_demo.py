import tempfile, threading, time
from pathlib import Path
from flask import Flask
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
from auth import install
import app

with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
    site=Flask("app",instance_path=td)
    install(site)
    for rule in app.app.url_map.iter_rules():
        if rule.endpoint in ("static","login","logout"):
            continue
        site.add_url_rule(rule.rule,rule.endpoint,app.app.view_functions[rule.endpoint],methods=list(rule.methods))
    server=make_server("127.0.0.1",0,site)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    out=Path("ekran-kaydi-v0.3.webm").resolve()
    browser=p.chromium.launch(channel="msedge",headless=True)
    context=browser.new_context(viewport={"width":1440,"height":960},device_scale_factor=1,record_video_dir=str(out.parent),record_video_size={"width":1440,"height":960})
    page=context.new_page()
    page.goto(f"http://127.0.0.1:{server.server_port}/login")
    page.fill("[name=username]","demo")
    page.fill("[name=password]","ornek-parola-v03")
    page.fill("[name=confirm]","ornek-parola-v03")
    page.click("button")
    page.wait_for_selector(".stats")
    time.sleep(2)
    page.click("[data-tab=predict]")
    page.wait_for_selector(".factor")
    time.sleep(3)
    svc=app.svc
    h,a=next((h,a) for h in svc.current_teams for a in svc.current_teams
             if h!=a and not ((svc.df.Season==svc.current_season)&(svc.df.HomeTeam==h)&(svc.df.AwayTeam==a)).any())
    page.select_option("#home",h)
    page.select_option("#away",a)
    page.wait_for_timeout(1800)
    page.click("#savePick")
    page.wait_for_selector("#saveMsg:not(:empty)")
    assert "Kaydedildi" in page.inner_text("#saveMsg"), page.inner_text("#saveMsg")
    time.sleep(2)
    page.click("[data-tab=model]")
    page.wait_for_selector("#mTbl tr")
    time.sleep(4)
    page.click("[data-tab=history]")
    page.wait_for_selector("#picks")
    time.sleep(4)
    page.click("[data-tab=dashboard]")
    time.sleep(3)
    video=page.video
    await_path=video.path()
    context.close()
    video.save_as(str(out))
    browser.close()
    server.shutdown()
    print("Saved:",out, "bytes:",out.stat().st_size, "temp recording:", await_path)


