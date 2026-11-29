"""Browser smoke test and genuine screenshot capture of running local lab."""
import argparse
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from ghost_signal.server import Lab
from ghost_signal.organizer import provision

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
            page.locator('button[data-view="evidence"]').click()
            page.locator("#theme-select").select_option("paper")
            page.locator("#mode-select").select_option("essential")
            expect(page.locator("h1")).to_have_text("Evidence inventory")
            expect(page.locator("html")).to_have_attribute("data-theme","paper")
            expect(page.locator("aside")).not_to_be_visible()
            page.screenshot(path=str(output/"10-essential-paper.png"),full_page=True)
            page.locator("#theme-select").select_option("graphite")
            page.locator("#mode-select").select_option("technical")
            expect(page.locator("h1")).to_have_text("Evidence inventory")
            expect(page.locator("aside")).not_to_be_visible()
            page.screenshot(path=str(output/"11-technical-graphite.png"),full_page=True)
            page.locator("#mode-select").select_option("professional")
            expect(page.locator("aside")).to_be_visible()
            page.locator(".menu summary").first.click()
            expect(page.locator(".menu").first).to_have_attribute("open","")
            page.keyboard.press("Escape")
            expect(page.locator(".menu").first).not_to_have_attribute("open","")
            page.set_viewport_size({"width":1024,"height":768})
            page.locator('button[data-view="track"]').click()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(path=str(output/"12-compact-professional.png"),full_page=True)
            page.set_viewport_size({"width":1440,"height":1000})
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
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            mobile.screenshot(path=str(output/"06-mobile.png"),full_page=True)
            assert not errors, errors
            event,invites,solutions=provision(["Team A","Team B"])
            staff=Lab(("127.0.0.1",0),event)
            worker=threading.Thread(target=staff.serve_forever,daemon=True);worker.start()
            try:
                base="http://127.0.0.1:"+str(staff.server_port)
                a=browser.new_page()
                a.goto(base)
                expect(a.locator("h1")).to_have_text("Team sign-in")
                a.locator('button[data-view="admin"]').click()
                expect(a.locator("h1")).to_have_text("Organizer console")
                a.locator("#admin-token").fill(invites["admin_token"])
                a.get_by_role("button",name="Load standings").click()
                expect(a.get_by_role("cell",name="Team A")).to_be_visible()
                a.reload()
                a.locator("#team-token").fill(invites["team_tokens"]["Team A"])
                a.get_by_role("button",name="Sign in").click()
                expect(a.locator("h1")).to_have_text("Experimental telemetry incident")
                a.locator('button[data-view="challenges"]').click()
                a.locator("#answer-GS-01").fill(solutions["Team A"][0]["answer"])
                a.locator("#answer-GS-01").locator("..").get_by_role("button",name="Submit").click()
                expect(a.locator("#score")).to_have_text("100 / 2500 pts")
                a.get_by_role("button",name="Sign out").click()
                expect(a.locator("h1")).to_have_text("Team sign-in")
                a.locator("#team-token").fill(invites["team_tokens"]["Team B"])
                a.get_by_role("button",name="Sign in").click()
                expect(a.locator("#score")).to_have_text("0 / 2500 pts")
                a.locator('button[data-view="report"]').click()
                a.locator("#report-0").fill("Synthetic test observation")
                with a.expect_download() as report:
                    a.get_by_role("button",name="Export report").click()
                assert report.value.suggested_filename=="investigation-report.txt"
                a.close()
            finally:
                staff.shutdown();staff.server_close();worker.join()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

if __name__=="__main__":
    main()
