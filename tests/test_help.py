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

    explain("Value", "10%")
    assert page.locator("#steps").input_value() == "0"
    page.get_by_role("button", name="Value", exact=True).click()
    explain("Earnings yield", "10.00%")
    page.locator("#newInput").fill("2")
    page.get_by_role("button", name="Apply").click()
    explain("Earnings yield", "4.00%")
    page.locator("#reset").click()
    page.select_option("#steps", "4")
    explain("Cash target", "$25,000.00")
    page.get_by_label("Position limit", exact=True).press("Home")
    page.get_by_label("Position limit", exact=True).press("ArrowRight")
    explain("Cash target", "$35,000.00")
    page.locator("#reset").click()
    page.select_option("#steps", "6")
    explain("Cash after fees", "$24,975.00")
    page.select_option("#steps", "7")
    explain("Monthly net change", "-$1,975.00")
    explain("Ending equity", "$98,025.00")
    explain("D shares", "150 shares")
    page.locator("#lesson").click()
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
