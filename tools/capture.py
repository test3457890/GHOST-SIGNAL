"""Browser smoke test and genuine screenshot capture of running local lab."""
import argparse
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from ghost_signal.server import Lab

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",default="docs/screenshots")
    args=p.parse_args()
    output=Path(args.output)
    output.mkdir(parents=True,exist_ok=True)
    server=Lab(("127.0.0.1",0))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto("http://127.0.0.1:"+str(server.server_port))
            expect(page.locator("h1")).to_have_text("Experimental telemetry incident")
            for i,(view,heading) in enumerate([("overview","Experimental telemetry incident"),("signals","Intercepted flight frame"),("track","Ground receiver track"),("evidence","Evidence inventory"),("challenges","Submit investigation findings")],1):
                page.locator(f'button[data-view="{view}"]').click()
                expect(page.locator("h1")).to_have_text(heading)
                page.screenshot(path=str(output/f"{i:02d}-{view}.png"),full_page=True)
            for i,(view,heading) in enumerate([("recorder","Recorder and radio evidence"),("report","Investigation report"),("admin","Organizer console")],7):
                page.locator(f'button[data-view="{view}"]').click()
                expect(page.locator("h1")).to_have_text(heading)
                page.screenshot(path=str(output/f"{i:02d}-{view}.png"),full_page=True)
            page.locator('button[data-view="challenges"]').click()
            page.locator("#answer-GS-01").fill("wrong")
            page.locator("section.challenge").first.get_by_role("button",name="Submit").click()
            expect(page.locator("section.challenge").first.locator("output")).to_have_text("Not accepted")
            for cid,answer in server.case["answers"].items():
                inp=page.locator("#answer-"+cid)
                inp.fill(answer)
                inp.locator("..").get_by_role("button",name="Submit").click()
                expect(inp.locator("..").locator("output")).to_have_text("Accepted")
            expect(page.locator("#score")).to_have_text("2500 / 2500 pts")
            page.reload()
            expect(page.locator("#score")).to_have_text("2500 / 2500 pts")
            page.locator('button[data-view="evidence"]').click()
            with page.expect_download() as dl:
                page.locator('a[href="/evidence/frame.hex"]').click()
            assert dl.value.suggested_filename=="frame.hex"
            mobile=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
            mobile.goto("http://127.0.0.1:"+str(server.server_port))
            expect(mobile.locator("h1")).to_have_text("Experimental telemetry incident")
            mobile.screenshot(path=str(output/"06-mobile.png"),full_page=True)
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

if __name__=="__main__":
    main()
