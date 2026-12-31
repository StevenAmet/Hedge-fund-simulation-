"""Optional Chromium checks for the explanations in the offline and Streamlit dashboard."""

import os
from pathlib import Path

import pytest

from src.export import export


@pytest.fixture
def browser():
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as pw:
        binary = os.environ.get("CHROMIUM_PATH", pw.chromium.executable_path)
        if not Path(binary).is_file():
            pytest.skip("Install Chromium with python -m playwright install chromium")
        instance = pw.chromium.launch(executable_path=binary)
        yield instance
        instance.close()


def test_explanations_follow_the_example(browser, tmp_path):
    page = browser.new_page(viewport={"width": 393, "height": 800}, has_touch=True, is_mobile=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(export(tmp_path).as_uri())
    page.set_default_timeout(4000)
    panel = page.get_by_role("tooltip")

    def explain(topic, expected):
        trigger = page.get_by_role("button", name=f"Explain {topic}", exact=True).first
        trigger.tap()
        assert expected in panel.inner_text()
        assert trigger.get_attribute("aria-describedby") == panel.get_attribute("id")
        box = panel.bounding_box()
        assert 0 <= box["x"] and box["x"] + box["width"] <= 393
        trigger.tap()
        assert not panel.is_visible()

    explain("Starting point", "$10,000")
    explain("Value", "10%")
    assert page.locator("#steps").input_value() == "0"
    page.get_by_role("button", name="Value", exact=True).click()
    explain("Earnings yield", "10.00%")
    page.locator("#newInput").fill("2")
    page.get_by_role("button", name="Apply").click()
    explain("Earnings yield", "4.00%")
    page.locator("#reset").click()
    page.select_option("#steps", "4")
    explain("Cash target", "$2,500.00")
    page.get_by_label("Position limit", exact=True).press("Home")
    page.get_by_label("Position limit", exact=True).press("ArrowRight")
    explain("Cash target", "$3,500.00")
    page.locator("#reset").click()
    page.select_option("#steps", "6")
    explain("Cash after fees", "$2,497.50")
    page.select_option("#steps", "7")
    explain("Monthly net change", "-$197.50")
    explain("Ending equity", "$9,802.50")
    explain("D shares", "15 shares")
    assert "Hold 15 shares" in page.locator("#afterCheck").inner_text()
    assert "$3.25" in page.locator("#afterCheck").inner_text()
    page.select_option("#steps", "0")
    page.get_by_role("button", name="All cash", exact=True).tap()
    page.select_option("#steps", "6")
    explain("Cash after fees", "$2,492.50")
    assert "+15 for D" in page.locator("#screen").inner_text()
    page.select_option("#steps", "7")
    explain("Ending equity", "$9,797.50")
    page.locator("#lesson").click()
    assert "$9,797.50" in page.locator("dialog").inner_text()
    explain("Votes", "15 percentage points")
    assert page.locator("dialog").is_visible()
    assert not errors


def test_help_hover_keyboard_and_coverage(browser, tmp_path):
    page = browser.new_page()
    page.goto(export(tmp_path).as_uri())
    panel = page.get_by_role("tooltip")
    trigger = page.get_by_role("button", name="Explain Momentum", exact=True)
    trigger.hover()
    assert "twelve months" in panel.inner_text()
    page.keyboard.press("Escape")
    assert not panel.is_visible()
    page.mouse.move(0, 0)
    page.locator(".rule-link").first.focus()
    page.keyboard.press("Tab")
    assert trigger.evaluate("button => button === document.activeElement")
    assert panel.is_visible()
    page.keyboard.press("Escape")
    assert not panel.is_visible()
    for step in range(8):
        page.locator("#nav button").nth(step).click()
        assert page.locator("#screen button.help").count()
        assert not page.locator("#screen th:not(:has(button.help))").count()
        assert page.locator("button.help").evaluate_all(
            "buttons => buttons.every(b => topics[b.dataset.help]?.[0])"
        )


def test_offline_page_never_presents_an_empty_month_menu(browser, tmp_path):
    html = export(tmp_path).as_uri()
    page = browser.new_page(java_script_enabled=False)
    page.goto(html)
    assert page.locator("#startup").is_visible()
    assert not page.locator("#month").is_visible()
    assert not page.locator("#steps").is_visible()
    page.close()
    page = browser.new_page()
    page.goto(html)
    assert not page.locator("#startup").is_visible()
    assert page.locator("#steps option").count() == 8
    for step in range(8):
        page.locator("#nav button").nth(step).click()
        assert page.locator("#month").is_disabled()
        assert not page.locator("#month").is_visible()
        assert page.locator("#screen").inner_text().strip()


def test_offline_amount_change(browser, tmp_path):
    page = browser.new_page(viewport={"width": 393, "height": 800}, is_mobile=True, has_touch=True)
    page.goto(export(tmp_path, capital=5000.50).as_uri())
    assert "$5,000.50" in page.locator("#title").inner_text()
    page.fill("#capitalInput", "0")
    page.locator(".balance-edit .action").tap()
    assert "positive" in page.locator("#capitalWarn").inner_text()
    page.fill("#capitalInput", "$12,345.67")
    page.locator(".balance-edit .action").tap()
    assert "$12,345.67" in page.locator("#title").inner_text()
    page.select_option("#steps", "7")
    assert "$12,107.62" in page.locator("#screen").inner_text()
    page.locator("#lesson").tap()
    assert "$12,107.62" in page.locator("dialog").inner_text()
    assert "Buy 1" in page.locator("dialog").inner_text()
