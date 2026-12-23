from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width":1366,"height":900})
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(Path("Offline-Studio.html").resolve().as_uri())
    page.set_default_timeout(4000)
    assert page.locator("#journey option").count()==2
    page.select_option("#journey","0")
    page.select_option("#filter",label="Route only")
    assert page.locator("#list tbody tr").count()==3
    page.select_option("#journey","1")
    assert page.locator("#list tbody tr").count()==1
    page.fill("#threshold","9000")
    assert page.is_disabled("#journey")
    page.click("#reset")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth")<=390
    assert not errors, errors
    browser.close()
