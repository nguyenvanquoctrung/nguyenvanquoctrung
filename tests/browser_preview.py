"""Offline Chromium smoke and viewport checks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from sys import argv
import os
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/"docs/index.html").as_uri()
with sync_playwright() as p:
    for width,height in [(1366,960),(390,844)]:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--single-process"])
        errors=[]; requests=[]
        context=browser.new_context(viewport={"width":width,"height":height},offline=True)
        page=context.new_page()
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.on("request",lambda request:requests.append(request.url) if request.url.startswith(("http:","https:")) else None)
        page.goto(html);page.wait_for_selector("#focus-cards article")
        assert page.locator("#focus-cards article").count()==2
        assert page.locator("#focus-cards a").count()==0
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "horizontal overflow"
        if len(argv)>1: page.screenshot(path=f"/tmp/portfolio-v3-{width}.png",full_page=True)
        page.locator("#tab-projects").click()
        assert page.locator("#project-cards article").count()==6
        page.locator("[data-filter=private]").click()
        assert page.locator("#project-cards article").count()==2
        assert page.locator("#project-cards a").count()==0
        page.locator("[data-filter=public]").click()
        assert page.locator("#project-cards article").count()==4
        assert page.locator("#project-cards a").count()==4
        page.locator("#lang").click()
        assert page.locator("html").get_attribute("lang")=="en"
        assert page.locator("#projects h2").inner_text()=="Selected projects"
        page.locator("#theme").click()
        assert page.locator("html").get_attribute("data-theme") in ("dark","light")
        page.locator("#tab-tools").click()
        assert page.locator("#tool-cards article").count()==4
        page.locator("#tab-tools").press("ArrowRight")
        assert page.locator("#activity").is_visible()
        assert page.locator("#log li").count()==4
        assert page.locator("#snake").evaluate("(img)=>img.complete && img.naturalWidth>0")
        page.locator("#tab-overview").click()
        assert page.locator("#metric").evaluate("(img)=>img.complete && img.naturalWidth>0")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        assert not requests, requests
        print(f"{width}x{height}: 19 checks passed; 0 external requests; 0 JS errors")
        context.close()
        browser.close()
