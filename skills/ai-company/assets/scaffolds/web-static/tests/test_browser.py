from __future__ import annotations

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import Page, expect  # noqa: E402

VIEWPORTS = {"mobile": (375, 812), "tablet": (768, 1024), "desktop": (1440, 900)}


@pytest.mark.parametrize("name", VIEWPORTS)
def test_renders_without_errors_or_overflow(page: Page, site_url: str, name: str) -> None:
    errors: list[str] = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    width, height = VIEWPORTS[name]
    page.set_viewport_size({"width": width, "height": height})
    page.goto(site_url + "/")
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 0, f"horizontal overflow of {overflow}px at {width}px"
    assert errors == []


def test_mobile_nav_toggle_contract(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 375, "height": 812})
    page.goto(site_url + "/")
    toggle = page.locator('[data-verify-unit="NavToggle"]')
    expect(toggle).to_have_attribute("data-verify-open", "false")
    toggle.click()
    expect(toggle).to_have_attribute("data-verify-open", "true")
    expect(
        page.get_by_role("navigation", name="Main").get_by_role("link", name="Work")
    ).to_be_visible()
    page.keyboard.press("Escape")
    expect(toggle).to_have_attribute("data-verify-open", "false")
