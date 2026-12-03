"""Exercise the real developer portal and protected requests in Chromium."""

import json
import os
import re
import socket
from datetime import UTC, datetime
from threading import Thread
from time import monotonic, sleep

import pytest
from playwright.sync_api import expect, sync_playwright
from sqlalchemy.orm import Session
from uvicorn import Config, Server

import app.main as web
from app.ingestion import ingest
from app.ogd_pincode import OgdPincodeCsvAdapter
from app.storage import create_database
from scripts.start_local import initialize_database, sqlite_url

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_BROWSER_TESTS") != "1",
    reason="Install Chromium and set RUN_BROWSER_TESTS=1 to run browser checks",
)


@pytest.fixture
def developer_portal(tmp_path, monkeypatch):
    database = tmp_path / "browser.db"
    initialize_database(database)
    engine = create_database(sqlite_url(database))
    monkeypatch.setattr(web, "engine", engine)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = Server(Config(web.app, loop="asyncio", log_level="warning"))
        worker = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = monotonic() + 10
            while not server.started and worker.is_alive() and monotonic() < deadline:
                sleep(0.02)
            assert server.started, "The test portal did not start"
            yield f"http://127.0.0.1:{port}"
        finally:
            server.should_exit = True
            worker.join(timeout=5)
            engine.dispose()


def test_developer_registers_runs_playground_and_revokes_key(developer_portal):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(f"{developer_portal}/developers", wait_until="domcontentloaded")
            page.get_by_label("Email").fill("developer@example.org")
            page.get_by_label("Password").fill("temporary-browser-test-password")
            page.get_by_role("button", name="Register", exact=True).click()
            expect(page.locator("#developer-message")).to_contain_text("Account created")
            page.get_by_role("button", name="Sign in", exact=True).click()
            page.get_by_role("button", name="Create key", exact=True).click()
            expect(page.locator("#new-key")).to_contain_text("bsk_")

            page.get_by_role("combobox", name="Endpoint").select_option("pincode")
            page.locator("#endpoint-parameter").fill("147004")
            page.get_by_role("button", name="Run request", exact=True).click()
            expect(page.locator("#request-status")).to_contain_text("200")
            payload = json.loads(page.locator("#api-response").inner_text())
            assert payload["data"]["pincode"] == "147004"
            assert payload["meta"]["api_version"] == "v1"
            expect(page.locator("#usage-today")).to_contain_text("Requests today (UTC): 1")
            expect(page.locator("#usage-today")).to_contain_text("100.0%")
            expect(page.locator("#usage-endpoints")).to_contain_text("/api/v1/locations/pincode/")

            page.get_by_role("button", name="Revoke key").click()
            expect(page.locator("#developer-key-list")).to_contain_text("revoked")
            page.get_by_role("button", name="Run request", exact=True).click()
            expect(page.locator("#request-status")).to_contain_text("401")
            assert json.loads(page.locator("#api-response").inner_text())["error"]["code"] == (
                "INVALID_API_KEY"
            )
        finally:
            browser.close()


@pytest.mark.parametrize("width,height", [(1440, 900), (390, 844)], ids=["desktop", "mobile"])
def test_heritage_arch_and_camera_move_with_scroll(developer_portal, width, height):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(developer_portal, wait_until="domcontentloaded")
            stage = page.locator(".heritage-stage")
            portal = page.locator(".heritage-portal")
            reveal = page.locator(".heritage-opening")
            photo = page.locator(".heritage-image")
            sheet = page.locator(".catalogue-sheet")
            vine = page.locator(".hero-vine-left")
            vines = page.locator(".hero-vines")
            birds = page.locator(".hero-perch img")
            crown_bird = page.locator(".hero-crown-bird")
            frame_life = page.locator(".hero-frame-life")
            hero_paper = page.locator(".hero-paper")
            cream_paper = page.locator(".catalogue-paper-drift")
            expect(stage).to_have_css("position", "sticky")
            assert stage.bounding_box()["height"] == height
            heading = page.locator(".heritage-copy")
            heading_box = heading.bounding_box()
            assert abs(heading_box["x"] + heading_box["width"] / 2 - width / 2) < 2
            portal_bounds = portal.bounding_box()
            assert heading_box["y"] + heading_box["height"] < portal_bounds["y"]
            assert portal_bounds["width"] <= width * 0.56
            photo_frame = photo.bounding_box()
            vine_bounds = vine.bounding_box()
            bird_bounds = birds.bounding_box()
            crown_bounds = crown_bird.bounding_box()
            expect(birds).to_have_attribute("src", "/static/images/birds-on-branch.webp")
            expect(crown_bird).to_have_js_property("naturalWidth", 310)
            assert crown_bounds["y"] < portal_bounds["y"]
            expect(page.locator(".hero-lotus")).to_have_count(1)
            cream_start = cream_paper.evaluate("(el) => getComputedStyle(el).transform")
            expect(photo).to_have_attribute("src", "/static/images/modhera-hero-small.webp")
            expect(photo).to_have_js_property(
                "currentSrc", f"{developer_portal}/static/images/modhera-hero.webp"
            )
            expect(reveal).to_have_css("mask-image", re.compile(r"heritage-arch\.svg"))
            expect(reveal).to_have_css("mask-size", re.compile(r"^[\d.]+px [\d.]+px$"))
            closed_mask = reveal.evaluate("(el) => getComputedStyle(el).maskSize")
            distance = stage.evaluate(
                "(stage) => stage.parentElement.offsetHeight - 2 * stage.offsetHeight"
            )
            scroll = "(top) => scrollTo({top, behavior: 'instant'})"
            page.evaluate(scroll, distance * 0.25)
            expect(reveal).not_to_have_css("mask-size", closed_mask)
            expect(vines).not_to_have_css("opacity", "1")
            expect(frame_life).not_to_have_css("opacity", "1")
            assert vine.bounding_box() == vine_bounds
            assert birds.bounding_box() == bird_bounds
            assert crown_bird.bounding_box() == crown_bounds
            expect(hero_paper).not_to_have_css("transform", "none")
            assert abs(stage.bounding_box()["y"]) < 2
            first_push = photo.bounding_box()
            assert first_push["width"] > photo_frame["width"]
            assert portal.bounding_box()["width"] > portal_bounds["width"]
            for side, direction in [("left", 1), ("right", -1)]:
                wheel = page.locator(f".heritage-wheel-{side}")
                rotation = wheel.evaluate(
                    "(el) => new DOMMatrixReadOnly(getComputedStyle(el).transform).b"
                )
                assert rotation * direction > 0
            expect(page.locator(".heritage-rangoli-left")).not_to_have_css("transform", "none")

            page.evaluate(scroll, distance * 0.69)
            expect(photo).to_have_css("filter", re.compile(r"blur\([1-9]\d*(?:\.\d+)?px\)"))
            partial_mask = reveal.evaluate("(el) => getComputedStyle(el).maskSize")
            page.evaluate(scroll, distance * 0.85)
            expect(reveal).not_to_have_css("mask-size", partial_mask)
            expect(reveal).to_have_css("opacity", "1")
            expect(photo).to_have_css("opacity", "1")
            assert portal.bounding_box()["width"] > width * 1.2
            assert portal.bounding_box()["y"] < 0
            pushed = photo.bounding_box()
            assert pushed["width"] > first_push["width"]
            assert pushed["width"] > photo_frame["width"] * 1.23
            assert pushed["y"] < photo_frame["y"]

            page.evaluate(scroll, distance + height / 2)
            expect(photo).to_have_css("filter", re.compile(r"blur\(1\d(?:\.\d+)?px\)"))
            expect(cream_paper).not_to_have_css("transform", cream_start)
            expect(page.get_by_role("button", name="Show matches")).to_have_css(
                "backdrop-filter", re.compile(r"blur\(8px\)")
            )
            assert abs(stage.bounding_box()["y"]) < 2
            assert abs(sheet.bounding_box()["y"] - height / 2) < 2
            assert page.evaluate(
                "() => document.elementFromPoint(innerWidth / 2, innerHeight * .75)"
                ".closest('.catalogue-sheet') !== null"
            )

            page.evaluate(scroll, distance + height + 220)
            assert stage.bounding_box()["y"] < -210

            page.evaluate(scroll, 0)
            expect(reveal).to_have_css("mask-size", closed_mask)
            expect(vines).to_have_css("opacity", "1")
            expect(frame_life).to_have_css("opacity", "1")
            expect(photo).to_have_css("filter", re.compile(r"^(none|blur\(0px\))$"))
            assert portal.bounding_box() == portal_bounds
            assert photo.bounding_box() == photo_frame

            page.get_by_role("link", name="Scroll to explore").click()
            assert page.url.endswith("#scheme-filters")
            expect(page.get_by_role("heading", name="Find a scheme")).to_be_in_viewport()
            expect(page.get_by_role("textbox", name="Search schemes")).to_be_in_viewport()
            expect(page.locator("#scheme-filters")).to_be_focused()
            expect(page.locator(".scheme-card").first).to_have_css(
                "background-color", "rgb(247, 240, 223)"
            )
            expect(page.locator(".scheme-card").first.locator(".freshness")).to_have_text(
                re.compile(r"Review needed|Recently checked")
            )
        finally:
            browser.close()


def test_hero_ornaments_move_at_rest_and_bell_sound_pauses_on_departure(developer_portal):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(developer_portal, wait_until="domcontentloaded")
            wheel = page.locator(".heritage-wheel-left")
            bell = page.locator(".heritage-bell-left")
            assert wheel.evaluate("(el) => getComputedStyle(el,'::before').animationName") == (
                "ambient-spin"
            )
            assert bell.evaluate("(el) => getComputedStyle(el,'::before').animationName") == (
                "ambient-bell"
            )
            motion = page.get_by_role("button", name="Pause motion")
            motion.click()
            expect(motion).to_have_attribute("aria-pressed", "true")
            assert wheel.evaluate(
                "(el) => getComputedStyle(el,'::before').animationPlayState"
            ) == "paused"
            motion.click()
            expect(motion).to_have_attribute("aria-pressed", "false")

            audio = page.locator(".hero-bell-sound")
            expect(audio).to_have_js_property("paused", True)
            page.get_by_role("button", name="Bell sound").click()
            expect(audio).to_have_js_property("paused", False)
            stage = page.locator(".heritage-stage")
            distance = stage.evaluate(
                "(stage) => stage.parentElement.offsetHeight - 2 * stage.offsetHeight"
            )
            page.evaluate("(top) => scrollTo({top, behavior: 'instant'})", distance * 0.9)
            expect(audio).to_have_js_property("paused", True)
            expect(stage).to_have_class(re.compile(r"ambient-offscreen"))
            page.evaluate("scrollTo({top: 0, behavior: 'instant'})")
            expect(audio).to_have_js_property("paused", False)
        finally:
            browser.close()


def test_mobile_scheme_discovery_with_reduced_motion(developer_portal):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            page.goto(developer_portal, wait_until="domcontentloaded")
            hero = page.get_by_role("heading", name="Public schemes. One place to look.")
            expect(hero).to_be_visible()
            expect(hero).to_have_css("animation-name", "none")
            expect(page.locator(".heritage-stage")).to_have_css("position", "relative")
            expect(page.locator(".heritage-portal")).to_have_css("transform", "none")
            expect(page.locator(".heritage-image")).to_have_css("transform", "none")
            expect(page.locator(".heritage-image")).to_have_css("filter", "none")
            expect(page.locator(".hero-vine-left")).to_have_css("transform", "none")
            expect(page.locator(".heritage-wheel-left")).to_have_css("transform", "none")
            expect(page.get_by_role("button", name="Pause motion")).to_be_hidden()
            assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")

            menu = page.get_by_role("button", name="Menu")
            navigation = page.get_by_role("navigation", name="Primary navigation")
            menu.click()
            expect(navigation.get_by_role("link", name="PIN lookup")).to_be_visible()
            page.keyboard.press("Escape")
            expect(menu).to_be_focused()
            expect(menu).to_have_attribute("aria-expanded", "false")

            page.get_by_role("textbox", name="Search schemes").fill("health")
            page.get_by_role("button", name="Show matches").click()
            assert page.url.endswith("#scheme-results")
            expect(page.get_by_role("heading", name="Scheme catalogue")).to_be_in_viewport()
            expect(page.get_by_role("link", name="Clear filters")).to_be_visible()
        finally:
            browser.close()


def test_scheme_cards_share_a_local_holo_foil(developer_portal):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"]
        )
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(f"{developer_portal}/#scheme-results", wait_until="domcontentloaded")
            if not page.evaluate("Boolean(document.createElement('canvas').getContext('webgl2'))"):
                pytest.skip("Chromium does not provide WebGL 2 in this environment")
            cards = page.locator(".scheme-card")
            canvas = page.locator(".scheme-card-foil")
            expect(canvas).to_have_count(0)
            with page.expect_response("**/static/vendor/holospot/engine.js") as bundle:
                cards.nth(0).hover()
            assert bundle.value.ok
            expect(cards.nth(0).locator("canvas.scheme-card-foil")).to_be_visible()
            first_canvas = canvas.element_handle()
            cards.nth(1).hover()
            expect(cards.nth(1).locator("canvas.scheme-card-foil")).to_be_visible()
            assert first_canvas.evaluate(
                "(canvas) => canvas === document.querySelector('.scheme-card-foil')"
            )
            page.mouse.move(4, 4)
            expect(canvas).to_have_count(0)
            details = cards.nth(0).get_by_role("link", name="View details")
            detail_path = details.get_attribute("href")
            details.click()
            expect(page).to_have_url(f"{developer_portal}{detail_path}")
        finally:
            browser.close()


def test_reference_authorizes_and_calls_api_without_external_assets(developer_portal):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.set_default_timeout(8000)
            outside_requests = []

            def stay_local(route):
                if route.request.url.startswith(f"{developer_portal}/"):
                    route.continue_()
                else:
                    outside_requests.append(route.request.url)
                    route.abort()

            page.route("**/*", stay_local)
            page.add_init_script("""
                window.blockedResources = [];
                document.addEventListener('securitypolicyviolation', event => {
                    window.blockedResources.push([event.violatedDirective, event.blockedURI]);
                });
            """)
            credentials = {"email": "reference@example.org", "password": "example-only-14-chars"}
            developers = f"{developer_portal}/api/v1/developers"
            assert page.request.post(f"{developers}/register", data=credentials).status == 201
            login = page.request.post(f"{developers}/login", data=credentials)
            assert login.status == 200
            issued = page.request.post(
                f"{developers}/keys",
                headers={"Authorization": f"Bearer {login.json()['session_token']}"},
            )
            assert issued.status == 201

            page.goto(f"{developer_portal}/reference", wait_until="domcontentloaded")
            expect(page.get_by_role("heading", name="BharatOS API", level=1)).to_be_visible()
            page.get_by_role("button", name="Authorize", exact=True).first.click()
            key_dialog = page.locator(".auth-container").filter(has_text="X-API-Key")
            key_dialog.locator("input").fill(issued.json()["key"])
            key_dialog.get_by_role("button", name="Apply credentials").click()
            key_dialog.get_by_role("button", name="Close", exact=True).click()

            operation = page.locator(".opblock").filter(
                has=page.locator('.opblock-summary-path[data-path="/api/v1/schemes"]')
            )
            operation.locator(".opblock-summary-control").click()
            operation.get_by_role("button", name="Try it out").click()
            with page.expect_response(
                lambda response: (
                    response.url.partition("?")[0] == f"{developer_portal}/api/v1/schemes"
                )
            ) as api_response:
                operation.get_by_role("button", name="Execute").click()
            response = api_response.value
            assert response.status == 200
            assert response.json()["meta"]["api_version"] == "v1"
            expect(operation.locator(".live-responses-table")).to_contain_text("200")
            assert not outside_requests
            assert page.evaluate("window.blockedResources") == []
        finally:
            browser.close()


def test_admin_shows_the_rejected_csv_line_without_source_values(
    developer_portal, tmp_path, monkeypatch
):
    token = "disposable-browser-admin-token-for-tests"
    monkeypatch.setattr(web, "ADMIN_TOKEN", token)
    snapshot = tmp_path / "invalid.csv"
    snapshot.write_text(
        "officename,pincode,district,statename\nPrivate fixture,123,D,S\n", encoding="utf-8"
    )
    with Session(web.engine) as session:
        with pytest.raises(ValueError, match="CSV line 2"):
            ingest(session, OgdPincodeCsvAdapter(snapshot, datetime.now(UTC).date()))


    with sync_playwright() as playwright:
        request = playwright.request.new_context(base_url=developer_portal)
        try:
            response = request.get("/api/v1/admin/overview", headers={"X-Admin-Token": token})
            assert response.ok
            failed = response.json()["recent_ingestion_runs"][0]
            assert failed["failure_code"] == "INVALID_CSV_ROW"
            assert failed["failure_position"] == 2
            assert "Private fixture" not in response.text()
        finally:
            request.dispose()
